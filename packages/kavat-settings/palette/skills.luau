-- /sk in the launcher: Kavat's skills. Enter runs one, with no model; one that changes the
-- system asks first, as it does anywhere.
function onQuery(text)
  noctalia.runAsync({ "kavat-ask", "skills" }, function(result)
    local results = {}
    -- a skill's line: its name for the command, its name, its level, and how it is launched
    for line in (result.stdout or ""):gmatch("[^\n]+") do
      local id, name, level, how = line:match("^(%S+)  (.-)  %((.-)%)%s*(.*)$")
      if id then
        local asks = level:find("with%-snapshot") and "asks first · " or ""
        local score = text == "" and 1 or noctalia.fuzzyScore(text, name .. " " .. how)
        if score then
          results[#results + 1] = { id = id, title = name, subtitle = asks .. (how ~= "" and how or "a skill of Kavat's"), glyph = "bolt", score = score }
        end
      end
    end
    launcher.setResults(text, results)
  end)
end

function onActivate(id)
  noctalia.runAsync({ "kavat-ask", "skill", id })
end
