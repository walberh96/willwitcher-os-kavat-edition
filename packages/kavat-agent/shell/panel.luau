-- Kavat's panel: the skills, what you ask, the tools it called, each with its level, and
-- what it answered. Super+Space opens it with the line ready to type in.
--
-- A skill is a button: pressing it runs its steps through the daemon, without the model,
-- so it answers at once and works with the brain stopped.
--
-- The panel decides nothing and runs nothing by itself: a request goes to `kavat-ask`,
-- which hands it to Kavat's brain, and what comes back is drawn. A call that changes the
-- system is asked about first: the question is the system's, left by `agent-confirm` and
-- handed here by `kavat-ask` as a line of its own, and it is drawn apart from the model's
-- words, with the exact command. With the panel closed it is the desktop's notification.

-- the conversation, the oldest first: { who = "you" | "kavat" | "call" | "problem", ... }
local said = {}
local busy = false
-- "up" or "down", and the model's name
local state, model = "", ""
-- the system's mode, for what the panel proposes: leaving a mode that is not Coder
local mode = ""
-- the line is a new control after each request, which is how it is emptied
local asked = 0
local draft = ""
-- the question that waits for a yes or a no: { tool, why, command }
local question = nil
local open = false
-- the skills pinned here, as `kavat-ask skills --json` gives them
local skills = {}

-- how a level is written beside a call, and its colour
local LEVELS = {
  read = { "read", "tertiary" },
  reversible = { "reversible", "secondary" },
  ["with-snapshot"] = { "snapshot", "primary" },
  privileged = { "password", "error" },
}

local function trim(text)
  return (text:gsub("^%s+", ""):gsub("%s+$", ""))
end

-- a call as it reads: mode.set(mode="gamer")
local function written(call)
  local parts = {}
  if type(call.args) == "table" then
    local names = {}
    for name in pairs(call.args) do
      names[#names + 1] = name
    end
    table.sort(names)
    for _, name in ipairs(names) do
      local value = call.args[name]
      parts[#parts + 1] = name .. "=" .. (type(value) == "string" and ('"' .. value .. '"') or tostring(value))
    end
  end
  return (call.tool or "?") .. "(" .. table.concat(parts, ", ") .. ")"
end

-- A call as a skill's step is written: the tool, then each argument as name=value. Nothing
-- when a value has what a step cannot carry.
local function step_of(call)
  local parts = { tostring(call.tool) }
  if type(call.args) == "table" then
    local names = {}
    for name in pairs(call.args) do
      names[#names + 1] = name
    end
    table.sort(names)
    for _, name in ipairs(names) do
      local value = tostring(call.args[name])
      if value == "" or value:find("[;\n]") then
        return nil
      end
      parts[#parts + 1] = name .. "=" .. value
    end
  end
  return table.concat(parts, " ")
end

local render

local function read_state()
  noctalia.runAsync({ "kavat-ask", "status" }, function(result)
    local now, name = (result.stdout or ""):match("^(%a+) (.-)%s*$")
    state, model = now or "down", name or ""
    render()
  end)
  noctalia.runAsync({ "kavat-mode" }, function(result)
    mode = (result.stdout or ""):match("^(%a+)") or ""
    render()
  end)
end

local function start()
  busy = true
  render()
  noctalia.runAsync("systemctl --user start kavatd kavat-agent; for n in $(seq 60); do kavat-ask status > /dev/null && break; sleep 1; done", function()
    busy = false
    read_state()
  end)
end

local function read_skills()
  noctalia.runAsync({ "kavat-ask", "skills", "--json" }, function(result)
    local all = noctalia.json.decode(result.stdout or "")
    skills = {}
    for _, skill in ipairs(type(all) == "table" and all or {}) do
      if skill.pinned then
        skills[#skills + 1] = skill
      end
    end
    render()
  end)
end

-- between single quotes for the shell, whatever it has inside
local function quoted(text)
  return "'" .. text:gsub("'", "'\\''") .. "'"
end

-- what you asked for, shown, and sent as arguments of `kavat-ask --json`
local function send(text, arguments)
  if busy then
    return
  end
  said[#said + 1] = { who = "you", text = text }
  busy = true
  asked = asked + 1
  draft = ""
  render()
  -- A request can take as long as the model, or as you with a question to answer: it is
  -- run as a stream, which has no time limit, and answers with one line.
  local answered = false
  noctalia.runStream("kavat-ask --json " .. arguments .. " || echo", function(line)
    if answered then
      return
    end
    local answer = noctalia.json.decode(line or "")
    if type(answer) == "table" and answer.asks ~= nil then
      -- a question came up, or went: shown here while the panel is open
      question = type(answer.asks) == "table" and answer.asks or nil
      if question and open then
        noctalia.runAsync({ "kavat-ask", "answer", "seen" }, function() end)
      end
      render()
      return
    end
    answered = true
    busy = false
    question = nil
    if type(answer) ~= "table" then
      said[#said + 1] = { who = "problem", text = "Kavat did not answer." }
    else
      local steps = {}
      for _, call in ipairs(type(answer.calls) == "table" and answer.calls or {}) do
        said[#said + 1] = { who = "call", call = call }
        steps[#steps + 1] = call.result == "ran" and call.exit == 0 and step_of(call) or nil
      end
      if type(answer.error) == "string" and answer.error ~= "" then
        said[#said + 1] = { who = "problem", text = answer.error }
        read_state()
      elseif trim(answer.answer or "") ~= "" then
        said[#said + 1] = { who = "kavat", text = trim(answer.answer) }
      end
      -- what took several steps, all of which went well, can be kept to do the same again
      if arguments == quoted(text) and #steps > 1 and #steps == #(answer.calls or {}) and #text <= 60 then
        said[#said + 1] = { who = "save", name = text, steps = table.concat(steps, "; ") }
      end
    end
    render()
  end)
end

local function ask(text)
  text = trim(text)
  if text ~= "" then
    send(text, quoted(text))
  end
end

-- what is under a skill's name on its button: its key, its phrase, or what it asks
local function under(skill)
  if type(skill.key) == "string" and skill.key ~= "" then
    return skill.key
  elseif skill.level == "with-snapshot" then
    return "asks first"
  elseif type(skill.phrases) == "table" and skill.phrases[1] then
    return "“" .. skill.phrases[1] .. "”"
  end
  return tostring(skill.level or "")
end

local function skill_button(skill)
  return ui.column({ key = "skill-" .. skill.id, gap = 1, paddingH = 10, paddingV = 7, radius = 8, fill = "surface_container", border = "outline_variant", borderWidth = 1,
    flexGrow = 1, width = 0, onClick = function() send(skill.name, "--skill " .. quoted(skill.id)) end }, {
    ui.label({ text = skill.name, fontSize = 13, fontWeight = "bold" }),
    ui.label({ text = (skill.own and "yours · " or "") .. under(skill), fontSize = 11, color = "on_surface_variant" }),
  })
end

-- the pinned skills, three to a row
local function skills_part()
  local rows = {
    ui.row({ align = "center", gap = 10 }, {
      ui.label({ text = "SKILLS", fontSize = 11, fontWeight = "bold", color = "on_surface_variant" }),
      ui.label({ text = "click, say or type · a click needs no model", fontSize = 11, color = "on_surface_variant", flexGrow = 1 }),
      ui.button({ text = "Manage ›", variant = "ghost", controlSize = "sm", onClick = function()
        noctalia.runAsync({ "kavat-shell", "msg", "panel-open", "kavat/settings:panel", "skills" }, function() end)
      end }),
    }),
  }
  for first = 1, #skills, 3 do
    local row = {}
    for at = first, first + 2 do
      row[#row + 1] = skills[at] and skill_button(skills[at]) or ui.row({ key = "skill-none-" .. at, flexGrow = 1, width = 0 }, {})
    end
    rows[#rows + 1] = ui.row({ key = "skills-" .. first, gap = 8 }, row)
  end
  return ui.column({ key = "skills", gap = 8, paddingH = 20, paddingV = 12 }, rows)
end

local function reply(word)
  question = nil
  render()
  noctalia.runAsync({ "kavat-ask", "answer", word }, function() end)
end

-- the question, drawn as the system's own: the tool, why it waits and the exact command
local function question_card()
  return ui.column({ key = "question", gap = 10, padding = 14, radius = 12, border = "primary", borderWidth = 1, fill = "surface_container" }, {
    ui.label({ text = "Kavat asks to run " .. tostring(question.tool), fontWeight = "bold" }),
    ui.label({ text = "Because " .. tostring(question.why) .. ".", fontSize = 12, color = "on_surface_variant", maxWidth = 620 }),
    ui.row({ fill = "surface", radius = 8, paddingH = 10, paddingV = 8 }, {
      ui.label({ text = tostring(question.command), fontFamily = "JetBrains Mono", fontSize = 12, maxWidth = 600 }),
    }),
    ui.row({ gap = 8, justify = "end" }, {
      ui.button({ text = "Deny", controlSize = "sm", onClick = function() reply("deny") end }),
      ui.button({ text = "Allow", variant = "primary", controlSize = "sm", onClick = function() reply("allow") end }),
    }),
  })
end

local function bubble(entry, index)
  if entry.who == "you" then
    return ui.row({ key = "said-" .. index, justify = "end" }, {
      ui.row({ fill = "primary", radius = 12, paddingH = 14, paddingV = 9 }, {
        ui.label({ text = entry.text, color = "on_primary", maxWidth = 500 }),
      }),
    })
  elseif entry.who == "call" then
    local level = LEVELS[entry.call.level] or { tostring(entry.call.level or ""), "outline" }
    local ended = ""
    if entry.call.result == "ran" and entry.call.exit ~= 0 then
      ended = "failed"
    elseif entry.call.result ~= "ran" and entry.call.result ~= nil then
      ended = tostring(entry.call.result)
    end
    return ui.row({ key = "said-" .. index, align = "center", gap = 8, paddingH = 4 }, {
      ui.label({ text = written(entry.call), fontFamily = "JetBrains Mono", fontSize = 12, color = "on_surface_variant", maxWidth = 520 }),
      ui.row({ radius = 8, paddingH = 7, paddingV = 1, border = level[2], borderWidth = 1 }, {
        ui.label({ text = level[1], fontSize = 10, color = level[2] }),
      }),
      ui.label({ text = ended, fontSize = 11, color = "error" }),
    })
  end
  if entry.who == "save" then
    -- kept under what you typed: typed again word for word, it runs without the model
    return ui.row({ key = "said-" .. index, paddingH = 4 }, {
      ui.button({ text = "Save as a skill", controlSize = "sm", onClick = function()
        noctalia.runAsync({ "kavat-ask", "skills", "new", entry.name, entry.name, entry.steps }, function(result)
          local id = trim(result.stdout or "")
          if id ~= "" then
            said[index] = { who = "kavat", text = "Saved as the skill " .. id .. ": its button is above, and typed again word for word it runs at once. The Skills page of the settings changes it." }
            read_skills()
          else
            said[index] = { who = "problem", text = trim(result.stderr or "") ~= "" and trim(result.stderr) or "It could not be saved." }
          end
          render()
        end)
      end }),
    })
  end
  return ui.row({ key = "said-" .. index, justify = "start" }, {
    ui.row({ fill = "surface_container", radius = 12, paddingH = 14, paddingV = 9 }, {
      ui.label({ text = entry.text, color = entry.who == "problem" and "error" or "on_surface", maxWidth = 560 }),
    }),
  })
end

function render()
  local up = state == "up"
  local head = ui.row({ align = "center", gap = 10, paddingH = 20, paddingV = 14 }, {
    ui.label({ text = "Kavat", fontSize = 17, fontWeight = "bold", flexGrow = 1 }),
    ui.label({ text = state == "" and "" or (up and "● " or "○ ") .. (up and "local" or "not running") .. (model ~= "" and (" · " .. model) or ""),
      fontSize = 12, color = up and "tertiary" or "on_surface_variant" }),
  })

  local talk = {}
  if #said == 0 then
    talk[#talk + 1] = ui.column({ key = "empty", gap = 6, padding = 8 }, {
      ui.label({ text = up and "Ask in your own words, in English." or "Kavat's brain is not running.", color = "on_surface_variant" }),
      ui.label({ text = up and "It can only call the system's typed tools. What changes the system is asked of you first."
        or "It runs on this machine, with a model served by Ollama, and nothing you say leaves it.",
        color = "on_surface_variant", fontSize = 12, maxWidth = 620 }),
    })
    if state == "down" then
      talk[#talk + 1] = ui.row({ key = "start", padding = 8 }, {
        ui.button({ text = "Start Kavat", variant = "primary", controlSize = "sm", enabled = not busy, onClick = start }),
      })
    end
  end
  for index, entry in ipairs(said) do
    talk[#talk + 1] = bubble(entry, index)
  end
  if question then
    talk[#talk + 1] = question_card()
  elseif busy and #said > 0 then
    talk[#talk + 1] = ui.row({ key = "thinking", paddingH = 4 }, { ui.label({ text = "…", color = "on_surface_variant", fontSize = 18 }) })
  end

  local line = ui.row({ align = "center", gap = 10, paddingH = 20, paddingV = 12 }, {
    ui.input({ key = "ask-" .. asked, placeholder = "Ask Kavat anything…", flexGrow = 1, frameVisible = false, focus = true, value = draft,
      onChange = function(text) draft = text end, onSubmit = ask }),
    ui.label({ text = "Super  Space", fontFamily = "JetBrains Mono", fontSize = 11, color = "on_surface_variant" }),
  })

  local parts = { head, ui.box({ height = 1, fill = "outline_variant" }) }
  if mode == "gamer" or mode == "incognito" then
    -- what makes sense now: the way out of the mode, which needs no model
    parts[#parts + 1] = ui.row({ key = "suggest", align = "center", gap = 10, paddingH = 20, paddingV = 8 }, {
      ui.label({ text = mode == "gamer" and "Gamer mode is on: Kavat's brain is stopped, its skills are not." or "Incognito is on: Kavat keeps nothing of what it is asked.",
        fontSize = 12, color = "on_surface_variant", flexGrow = 1 }),
      ui.button({ text = mode == "gamer" and "Leave Gamer" or "Leave Incognito", controlSize = "sm", enabled = not busy, onClick = function()
        send("Coder mode", "--skill 'coder-mode'")
        -- the mode is read again once the skill has had the time to change it
        noctalia.runAsync("sleep 3", function() read_state() end)
      end }),
    })
    parts[#parts + 1] = ui.box({ height = 1, fill = "outline_variant" })
  end
  if #skills > 0 then
    parts[#parts + 1] = skills_part()
    parts[#parts + 1] = ui.box({ height = 1, fill = "outline_variant" })
  end
  for _, part in ipairs({
    ui.scroll({ key = "talk", flexGrow = 1, gap = 12, padding = 20, stickToBottom = true }, talk),
    ui.box({ height = 1, fill = "outline_variant" }),
    line,
  }) do
    parts[#parts + 1] = part
  end
  panel.render(ui.column({ gap = 0, flexGrow = 1 }, parts))
end

function onOpen(context)
  -- the line is ready to type in each time the panel opens
  asked = asked + 1
  open = true
  -- opened with something to ask, as the launcher's /a does: it is asked at once
  if type(context) == "string" and trim(context) ~= "" and not busy then
    send(trim(context), quoted(trim(context)))
  end
  if question then
    noctalia.runAsync({ "kavat-ask", "answer", "seen" }, function() end)
  end
  render()
  read_state()
  read_skills()
end

function onClose()
  open = false
  -- a question nobody is looking at goes to the desktop's notifications
  if question then
    noctalia.runAsync({ "kavat-ask", "answer", "later" }, function() end)
  end
end
