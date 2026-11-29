"""Kavat: OpenJarvis' orchestrator, helped to get things right with a small model.

This is the system's own agent, added to OpenJarvis' registry of agents as `kavat`. It
is the orchestrator, which loops over the model's tool calls, with what the design gives
a small model so that it is reliable with many tools:

- **Few tools at a time.** Before a request goes to the model, the tools that fit its
  words are chosen, and the model is shown only those. OpenJarvis shows every tool every
  time; with eighty, a model of a few billion parameters picks badly.
- **A call written as text is still a call.** A small model often writes the arguments of
  a call, or the whole call, as text in its answer instead of making the call. When what
  it wrote can only be one tool's call, that tool is called. Otherwise it is asked once
  more, with words that say what went wrong.
- **No tool, said plainly.** When nothing fits, the answer says so, and nothing is made up.

- **Which request a call is part of.** Each call carries the number of the person's
  request it was made for, as `_asked`. kavatd's bridge needs it: after a tool whose answer
  was written by others, a page, a file, a log, the calls of that request that change
  something wait for the person, and the next request begins clean.

The tools themselves are kavatd's: checked, at their level, logged and confirmed there.
Nothing here decides whether a call may run.
"""

from __future__ import annotations

import json
import math
import re
import threading
from typing import Any, List, Optional

from openjarvis.agents._stubs import AgentContext, AgentResult
from openjarvis.agents.orchestrator import OrchestratorAgent
from openjarvis.core.registry import AgentRegistry
from openjarvis.core.types import ToolCall, ToolResult

# how many tools the model is shown for a request
SHOWN = 8
# words that say nothing about which tool is meant
COMMON = frozenset(
    "a an the to of in on at for from with and or is are be it its this that my me i you your "
    "please can could would will do does what which how many much there any some now".split()
)
# other ways of saying what the tools' own words say
ALIKE = {
    "louder": "volume", "quieter": "volume", "sound": "volume", "audio": "volume", "silence": "mute", "silent": "mute",
    "dark": "theme", "light": "theme", "colors": "theme", "colours": "theme", "palette": "theme", "accent": "theme",
    "background": "wallpaper", "install": "packages", "remove": "packages", "uninstall": "packages",
    "app": "packages", "program": "packages", "package": "packages", "update": "packages",
    "gamer": "mode", "coder": "mode", "incognito": "mode", "gaming": "mode", "private": "mode",
    "remind": "reminder", "note": "notes", "todo": "notes", "task": "notes",
    "window": "windows", "workspace": "workspaces", "desktop": "workspaces",
    "internet": "network", "vpn": "network", "connection": "network", "connected": "network",
    "mic": "microphone", "sleep": "suspend", "restart": "reboot", "poweroff": "shutdown",
    "upgrade": "update", "health": "doctor", "errors": "logs", "journal": "logs", "log": "logs",
    "cpu": "processes", "ram": "processes", "capture": "screenshot", "preferences": "settings",
    "remember": "memory", "recall": "memory", "forget": "memory", "remembered": "memory", "know": "memory",
    "wrong": "doctor", "problem": "doctor", "problems": "doctor", "broken": "doctor", "healthy": "doctor",
}


def words(text: str) -> List[str]:
    """The words of a text that can tell one tool from another, each in a plain form."""
    found = []
    for word in re.findall(r"[a-z0-9]+", text.lower().replace("_", " ")):
        if word in COMMON or len(word) < 2:
            continue
        found.append(word)
        if word in ALIKE:
            found.append(ALIKE[word])
        # a plural and its singular are the same word here
        if word.endswith("s") and len(word) > 3:
            found.append(word[:-1])
    return found


def fitting(request: str, tools: List[Any], shown: int = SHOWN) -> List[Any]:
    """The tools that fit a request best, the best first. All of them when they are few."""
    if len(tools) <= shown:
        return list(tools)
    asked = words(request)
    described = [(tool, words(f"{tool.spec.name} {tool.spec.name} {tool.spec.description}")) for tool in tools]
    # a word that few tools have tells more than one that many have
    counts: dict[str, int] = {}
    for _, has in described:
        for word in set(has):
            counts[word] = counts.get(word, 0) + 1
    scored = []
    for order, (tool, has) in enumerate(described):
        have = set(has)
        score = sum(math.log(1 + len(tools) / counts[word]) for word in set(asked) if word in have)
        scored.append((-score, order, tool))
    scored.sort()
    best = [tool for score, _, tool in scored[:shown] if score < 0]
    # nothing in the request names a tool: the model sees the first ones, and may say none fits
    return best or [tool for _, _, tool in scored[:shown]]


def written_call(text: str, tools: List[Any]) -> Optional[ToolCall]:
    """The call a model wrote as text, when it can be only one tool's.

    It may have written the arguments alone, `{"mode": "gamer"}`, or the call whole,
    `{"name": "mode_set", "arguments": {...}}`, with or without a fence around it.
    """
    for candidate in re.findall(r"\{.*\}", text, flags=re.S)[:1]:
        try:
            given = json.loads(candidate)
        except ValueError:
            return None
        if not isinstance(given, dict):
            return None
        by_name = {tool.spec.name: tool for tool in tools}
        named = given.get("name") or given.get("tool") or given.get("function")
        if isinstance(named, dict):
            named, given = named.get("name"), named
        if isinstance(named, str) and named in by_name:
            arguments = given.get("arguments", given.get("parameters", given.get("input", {})))
            if isinstance(arguments, str):
                try:
                    arguments = json.loads(arguments)
                except ValueError:
                    return None
            if isinstance(arguments, dict):
                return ToolCall(id="kavat-written", name=named, arguments=json.dumps(arguments))
            return None
        # arguments alone: the one tool that takes exactly these, with all it requires
        if not given:
            return None
        takes = []
        for tool in tools:
            schema = tool.spec.parameters or {}
            properties = set((schema.get("properties") or {}).keys())
            required = set(schema.get("required") or [])
            if set(given) <= properties and required <= set(given):
                takes.append(tool)
        if len(takes) == 1:
            return ToolCall(id="kavat-written", name=takes[0].spec.name, arguments=json.dumps(given))
    return None


@AgentRegistry.register("kavat")
class KavatAgent(OrchestratorAgent):
    """The orchestrator, shown few tools at a time and forgiven a call written as text."""

    agent_id = "kavat"
    _default_temperature = 0.2
    _default_max_turns = 6

    def __init__(self, *args: Any, **kwargs: Any) -> None:
        super().__init__(*args, **kwargs)
        self._every_tool = list(self._tools)
        self._one_at_a_time = threading.Lock()
        # the person's requests, numbered from when the brain started
        self._request = 0

    def _with_tools(self, tools: List[Any]):
        """An executor over some of the tools, made as the agent's own was. Each call it
        runs says which request it is part of, whatever the model wrote there."""
        from openjarvis.tools._stubs import ToolExecutor

        request = self._request

        class Numbered(ToolExecutor):
            def execute(self, tool_call: ToolCall) -> ToolResult:
                try:
                    given = json.loads(tool_call.arguments) if tool_call.arguments else {}
                except ValueError:
                    given = None
                if isinstance(given, dict):
                    given["_asked"] = request
                    tool_call = ToolCall(id=tool_call.id, name=tool_call.name, arguments=json.dumps(given))
                return super().execute(tool_call)

        whole = self._executor
        return Numbered(
            tools,
            bus=getattr(whole, "_bus", None),
            capability_policy=getattr(whole, "_capability_policy", None),
            agent_id=self.agent_id,
            interactive=getattr(whole, "_interactive", False),
            confirm_callback=getattr(whole, "_confirm_callback", None),
            rate_limiter=getattr(whole, "_rate_limiter", None),
        )

    def run(self, input: str, context: Optional[AgentContext] = None, **kwargs: Any) -> AgentResult:
        with self._one_at_a_time:
            self._request += 1
            shown = fitting(input, self._every_tool)
            whole_tools, whole_executor = self._tools, self._executor
            self._tools, self._executor = shown, self._with_tools(shown)
            try:
                result = super().run(input, context, **kwargs)
                if result.tool_results or not shown:
                    return result
                call = written_call(result.content or "", shown)
                if call is None and self._looks_like_a_call(result.content or ""):
                    # asked once more, told what went wrong
                    again = (
                        f"{input}\n\n(Your last answer wrote a tool call as text. Do not write JSON in your answer: "
                        "call the tool itself, or answer in a sentence if no tool fits.)"
                    )
                    second = super().run(again, context, **kwargs)
                    if second.tool_results:
                        return second
                    call = written_call(second.content or "", shown)
                    result = second
                if call is None:
                    return result
                done: ToolResult = self._executor.execute(call)
                said = done.content if isinstance(done.content, str) else str(done.content)
                metadata = dict(result.metadata)
                metadata["kavat_written_call"] = call.name
                return AgentResult(content=said, tool_results=[done], turns=result.turns, metadata=metadata)
            finally:
                self._tools, self._executor = whole_tools, whole_executor

    @staticmethod
    def _looks_like_a_call(text: str) -> bool:
        text = text.strip()
        return text.startswith(("{", "```", "<tool_call>")) or '"arguments"' in text or '"name"' in text
