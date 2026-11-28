--!nonstrict
-- The island: under the bar while Kavat listens, thinks and speaks. Its whiskers move
-- with what it is doing, and what it says is followed word by word.
--
-- It only draws the state the voice's service keeps. The words are timed by how long the
-- voice lasts, which `kavat-voice` says: each word gets its share by its length.

local voice = noctalia.state.get("voice") or {}
-- since this state began, in milliseconds
local elapsed = 0
local drawn = -1000

local WHISKERS = 13

-- one side's whiskers: bars whose heights move as a wave, stronger near the face
local function whiskers(side, strength)
  local bars = {}
  for index = 1, WHISKERS do
    local near = side == "left" and index or (WHISKERS + 1 - index)
    local wave = math.sin(elapsed / 140 + near * 0.9) * 0.5 + math.sin(elapsed / 90 + near * 1.7) * 0.5
    local height = 3 + math.floor(math.abs(wave) * 26 * strength * (0.35 + 0.65 * near / WHISKERS))
    bars[#bars + 1] = ui.box({ key = side .. index, width = 3, height = height, radius = 2, fill = "primary", opacity = 0.25 + 0.75 * near / WHISKERS })
  end
  return ui.row({ align = "center", gap = 6, height = 40 }, bars)
end

-- how far into the words the voice is, by the time gone of what it lasts
local function spoken(words, lasts)
  if lasts <= 0 then
    return #words
  end
  local total = 0
  for _, word in ipairs(words) do
    total = total + #word + 1
  end
  local reached, at = elapsed / 1000 / lasts * total, 0
  for index, word in ipairs(words) do
    at = at + #word + 1
    if at >= reached then
      return index
    end
  end
  return #words
end

local function render()
  local state = voice.state
  local strength = state == "speaking" and 1 or state == "listening" and 0.55 or 0.18
  local caption, meta
  if state == "listening" then
    caption = ui.label({ text = "▏", color = "on_surface_variant", fontSize = 16 })
    meta = { ui.box({ width = 8, height = 8, radius = 4, fill = "error" }), ui.label({ text = "Listening", fontWeight = "bold", fontSize = 12 }),
      ui.label({ text = "Release the talk key to send", fontSize = 12, color = "on_surface_variant" }) }
  elseif state == "thinking" then
    caption = ui.label({ text = tostring(voice.heard or ""), fontSize = 16, maxWidth = 540 })
    meta = { ui.label({ text = "Thinking", fontWeight = "bold", fontSize = 12 }), ui.label({ text = "On this machine, offline", fontSize = 12, color = "on_surface_variant" }) }
  else
    local words = {}
    for word in tostring(voice.answer or ""):gmatch("%S+") do
      words[#words + 1] = word
    end
    local now = spoken(words, tonumber(voice.lasts) or 0)
    -- the words said, the one being said, and the ones to come, in lines of about fifty letters
    local lines, line, width = {}, {}, 0
    for index, word in ipairs(words) do
      if width + #word > 50 and #line > 0 then
        lines[#lines + 1] = ui.row({ key = "line" .. #lines, gap = 5, justify = "center" }, line)
        line, width = {}, 0
      end
      line[#line + 1] = ui.label({ key = "w" .. index, text = word, fontSize = 16, fontWeight = index == now and "bold" or "normal",
        color = index == now and "primary" or index < now and "on_surface" or "on_surface_variant" })
      width = width + #word + 1
    end
    if #line > 0 then
      lines[#lines + 1] = ui.row({ key = "line" .. #lines, gap = 5, justify = "center" }, line)
    end
    -- a long answer shows the lines around the word being said
    caption = ui.column({ gap = 2, align = "center" }, lines)
    meta = { ui.label({ text = "Speaking", fontWeight = "bold", fontSize = 12 }),
      ui.label({ text = "Tap the talk key to stop, hold it to answer", fontSize = 12, color = "on_surface_variant" }) }
  end
  layer.render(ui.column({ gap = 10, paddingH = 28, paddingV = 16, radius = 18, fill = "surface", border = "primary", borderWidth = 1, align = "center" }, {
    ui.row({ align = "center", gap = 14, justify = "center" }, {
      whiskers("left", strength),
      ui.glyph({ name = "cat", size = 44, color = "primary" }),
      whiskers("right", strength),
    }),
    caption,
    ui.row({ align = "center", gap = 8, justify = "center" }, meta),
  }))
end

noctalia.state.watch("voice", function(value)
  if type(value) == "table" then
    if value.state ~= voice.state or value.answer ~= voice.answer then
      elapsed = 0
    end
    voice = value
    drawn = -1000
    render()
  end
end)

function onFrameTick(deltaMs)
  elapsed = elapsed + deltaMs
  -- twenty times a second is enough for whiskers and words
  if elapsed - drawn >= 50 then
    drawn = elapsed
    render()
  end
end

layer.setNeedsFrameTick(true)
render()
