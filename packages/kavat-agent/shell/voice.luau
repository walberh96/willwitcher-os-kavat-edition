--!nonstrict
-- The voice's service: `kavat-voice` tells it what Kavat is doing, and it shows the island
-- under the bar while there is something to show.
--
--   kavat-shell msg plugin kavat/agent:voice all state '{"state": "listening", ...}'
--
-- The island reads the same state, which outlives its own surface.

local function shown(voice)
  return type(voice) == "table" and (voice.state == "listening" or voice.state == "thinking" or voice.state == "speaking")
end

function onIpc(event, payload)
  if event ~= "state" then
    return
  end
  local voice = noctalia.json.decode(payload or "")
  if type(voice) ~= "table" then
    return
  end
  local was = shown(noctalia.state.get("voice"))
  noctalia.state.set("voice", voice)
  if shown(voice) and not was then
    noctalia.layer.show("island")
  elseif was and not shown(voice) then
    noctalia.layer.hide("island")
  end
end
