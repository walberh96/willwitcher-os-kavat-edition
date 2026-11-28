-- /a in the launcher: what is typed after it is asked of Kavat, in its panel.
function onQuery(text)
  local asked = text:gsub("^%s+", ""):gsub("%s+$", "")
  if asked == "" then
    launcher.setResults(text, { { id = "", title = "Ask Kavat", subtitle = "Type what you want, in English, and press Enter", glyph = "sparkles", score = 1 } })
    return
  end
  launcher.setResults(text, { { id = asked, title = "Ask Kavat", subtitle = asked, glyph = "sparkles", score = 1 } })
end

function onActivate(id)
  if id == "" then
    noctalia.runAsync({ "kavat-shell", "msg", "panel-open", "kavat/agent:panel" })
  else
    noctalia.runAsync({ "kavat-shell", "msg", "panel-open", "kavat/agent:panel", id })
  end
end
