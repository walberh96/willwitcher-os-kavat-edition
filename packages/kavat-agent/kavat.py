#!/usr/bin/env python3
"""Make OpenJarvis' source the brain of Kavat: kavat.py <source folder>

OpenJarvis is taken as it comes, at one commit. This changes the few places where what it
does by itself is against what the system promises, before it is built:

- Its tools that run a command or code, or write wherever they are told, are not there.
  A setting cannot bring them back: their modules say they are not part of Kavat. The
  agent's hands are kavatd's typed tools, and nothing else.
- With its engine down it looks for any other engine that answers, a cloud one too. Here
  it does not: with no local model, it says so. And its engines that are somebody else's
  servers are not there at all, so that a key left in the session cannot turn one on.
- It asks PyPI whether there is a newer version each time it starts. Here it never does:
  the system brings its new versions.
- Its usage analytics, off unless agreed to, cannot be turned on.
- Of its speech layer, what listens is faster-whisper and what speaks is Supertonic,
  voice.py beside this, added to its registry: both on this machine. The ones that send
  your voice or its words to somebody else's servers are not there, and neither is Kokoro,
  which would bring PyTorch.
- Kavat's own agent, agent.py beside this, is added to its registry of agents.

Each change checks that the text it replaces is there, so that a new version of
OpenJarvis that moved it stops the build instead of going by unchanged.
"""
import pathlib
import sys

# the tools that give the model a shell, an interpreter, or its own way to write or to
# make itself more
OUT = ('shell_exec', 'docker_shell_exec', 'code_interpreter', 'code_interpreter_docker', 'repl', 'db_query',
       'file_write', 'apply_patch', 'skill_manage')

# the engines that are not on this machine
CLOUD = ('cloud', 'nim', 'litellm', 'apple_fm')

# what listens or speaks through somebody else's servers, and Kokoro
SPEECH_OUT = ('openai_whisper', 'deepgram', 'cartesia_tts', 'elevenlabs_tts', 'openai_tts', 'kokoro_tts')

SPEECH_STUB = '''"""Not part of Kavat.

Kavat listens with faster-whisper and speaks with Supertonic, both on this machine.
"""
raise ImportError("{name} is not part of Kavat: its voice is on this machine")
'''

CLOUD_STUB = '''"""Not part of Kavat.

This engine of OpenJarvis' sends what is asked to somebody else's servers. Kavat's model
runs on this machine, and nothing that is said to it leaves.
"""
raise ImportError("the {name} engine is not part of Kavat: its model runs on this machine")
'''

STUB = '''"""Not part of Kavat.

This tool of OpenJarvis' runs commands or code, or writes where it is told. Kavat's agent
never gets that: what it can do to the system is kavatd's typed tools.
"""
raise ImportError("{name} is not part of Kavat: the agent's tools are kavatd's")
'''


def change(path, old, new, count=1):
    text = path.read_text()
    if text.count(old) != count:
        sys.exit(f'kavat.py: {path}: expected {count} of {old!r}, found {text.count(old)}')
    path.write_text(text.replace(old, new))


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    source = pathlib.Path(sys.argv[1]) / 'src' / 'openjarvis'

    tools = source / 'tools' / '__init__.py'
    for name in OUT:
        change(tools, f'    "{name}",\n', '')
        module = source / 'tools' / f'{name}.py'
        if not module.is_file():
            sys.exit(f'kavat.py: {module} is not there')
        module.write_text(STUB.format(name=name))

    change(source / 'engine' / '_discovery.py',
           '    candidates = [\n        (key, engine)\n        for key, engine in discover_engines(config)\n',
           '    # Kavat: no other engine stands in for the one that was asked for.\n    return None\n'
           '    candidates = [\n        (key, engine)\n        for key, engine in discover_engines(config)\n')

    # the engines that are somebody else's servers: not there, whatever keys the session has
    change(source / 'engine' / '__init__.py', 'import openjarvis.engine.nim  # noqa: F401\n', '')
    for name in CLOUD:
        module = source / 'engine' / f'{name}.py'
        if not module.is_file():
            sys.exit(f'kavat.py: {module} is not there')
        module.write_text(CLOUD_STUB.format(name=name))

    change(source / 'cli' / '__init__.py',
           '    skip_update_check = _should_skip_update_check(ctx, sys.argv[1:])\n',
           '    # Kavat: new versions come with the system; PyPI is never asked.\n    skip_update_check = True\n')

    change(source / 'analytics' / 'identity.py',
           '    """Return True if analytics is enabled in config."""\n    return cfg.enabled\n',
           '    """Kavat: nothing about its use is sent anywhere, whatever the settings say."""\n    return False\n')
    # the voice: Supertonic in, what is not of this machine out
    speech = source / 'speech'
    for name in SPEECH_OUT:
        module = speech / f'{name}.py'
        if not module.is_file():
            sys.exit(f'kavat.py: {module} is not there')
        module.write_text(SPEECH_STUB.format(name=name))
    (speech / 'supertonic_tts.py').write_text(pathlib.Path(__file__).with_name('voice.py').read_text())
    change(speech / '__init__.py', 'for _mod in ("cartesia_tts", "elevenlabs_tts", "kokoro_tts", "openai_tts"):', 'for _mod in ("supertonic_tts",):')
    change(speech / '__init__.py', 'for _mod in ("faster_whisper", "openai_whisper", "deepgram"):', 'for _mod in ("faster_whisper",):')
    change(speech / '_tts_discovery.py', 'TTS_BACKEND_ORDER = ("kokoro", "openai_tts", "cartesia", "elevenlabs")', 'TTS_BACKEND_ORDER = ("supertonic",)')
    change(speech / '_tts_discovery.py', '    "kokoro": "bm_george",  # British male\n', '    "supertonic": "F2",  # Kavat\'s\n')
    # Kavat's own agent, beside OpenJarvis' own, in its registry
    plugin = pathlib.Path(__file__).with_name('agent.py')
    (source / 'agents' / 'kavat.py').write_text(plugin.read_text())
    change(source / 'agents' / '__init__.py',
           'try:\n    import openjarvis.agents.orchestrator  # noqa: F401\nexcept ImportError:\n    pass\n',
           'try:\n    import openjarvis.agents.orchestrator  # noqa: F401\nexcept ImportError:\n    pass\n\n'
           '# Kavat: the system\'s own agent, over the orchestrator\nimport openjarvis.agents.kavat  # noqa: F401\n')
    print('kavat.py: OpenJarvis is ready to be built as Kavat\'s brain')


if __name__ == '__main__':
    main()
