//! kavat-ask: the terminal's way to the daemon. What `kavat ask` will run.
//!
//! `tools`, `call` and `log` carry requests to kavatd and show the answers. What is said
//! in your own words goes to Kavat's brain, the service kavat-agent, which listens on this
//! machine only: it chooses the tools, and they still run through kavatd, which checks
//! them and asks you on the desktop. This decides nothing.

use kavatd::serve;
use serde_json::{Map, Value, json};
use std::io::{BufRead, IsTerminal, Read, Write};
use std::net::TcpStream;
use std::os::unix::net::UnixStream;
use std::process::{Command, Stdio};

const USAGE: &str = "\
usage: kavat-ask tools [words]            the tools, or the ones that fit some words
       kavat-ask call <tool> [name=value…]  run a tool; one that changes the system shows
                                          its command first and waits for a yes
       kavat-ask log [number]             the last calls, 20 unless a number says otherwise
       kavat-ask log --json [number]      the same, for a program
       kavat-ask \"<what you want>\"        in your own words: Kavat answers, and does it
       kavat-ask --json \"<what you want>\" the same, for a program: the answer and the calls it made
       kavat-ask skills [--json]          the skills: what runs with one click or one phrase
       kavat-ask skill <name>             run one; what you say word for word as a skill's
                                          phrase runs it too, without the model
       kavat-ask skills pin <name> on|off      its button on Kavat's panel, or not
       kavat-ask skills new <name> <phrase> <step; step…>   a skill of your own, in
                                          ~/.config/kavat/skills; a step is a tool and its
                                          arguments, as in: mode.set gamer; volume.mute true
       kavat-ask skills delete <name>     delete one of your own
       kavat-ask skills key <name> <keys>  a key of the desktop's for one of your own, as in
                                          Super+F9; with \"\" it has none. A key the desktop
                                          already has is not taken from it
       kavat-ask skills at <name> <when>  what launches one of your own by itself: login,
                                          \"mode gamer\" for entering a mode, or an hour of
                                          every day, as 08:30; with \"\", nothing does
       kavat-ask skills sync              give the desktop the skills' keys and hours again,
                                          after changing a skill's file by hand
       kavat-ask skills happened <what>   run the skills that login, or \"mode gamer\", launches
       kavat-ask status                   whether Kavat is listening, and the model it has
       kavat-ask answer allow|deny        answer the question Kavat is waiting on; `seen` says
                                          it is being shown here, `later` that it no longer is";

const CLIENT: &str = "kavat-ask";

fn text(value: &Value) -> &str {
    value.as_str().unwrap_or("")
}

/// A command line as a person would type it, for showing only: it is never run from this.
fn shown(command: &Value) -> String {
    let quoted = |argument: &Value| {
        let argument = text(argument);
        let plain = !argument.is_empty() && argument.chars().all(|c| c.is_ascii_alphanumeric() || "-_./=@%+:,".contains(c));
        if plain { argument.to_string() } else { format!("'{}'", argument.replace('\'', "'\\''")) }
    };
    command.as_array().map(|arguments| arguments.iter().map(quoted).collect::<Vec<_>>().join(" ")).unwrap_or_default()
}

/// The answer when the daemon said no; the answer itself when it said yes.
fn accepted(answer: Value) -> Result<Value, String> {
    if answer["ok"] == true { Ok(answer) } else { Err(text(&answer["error"]).to_string()) }
}

/// Arguments as they are typed after `kavat-ask call`.
fn pairs(arguments: &Value) -> String {
    let pair = |(name, value): (&String, &Value)| format!("{name}={}", value.as_str().map_or(value.to_string(), str::to_string));
    arguments.as_object().into_iter().flatten().map(pair).collect::<Vec<_>>().join(" ")
}

/// How a call is undone, when its tool says how.
fn way_back(undo: &Value) -> Option<String> {
    match (undo["tool"].as_str(), undo["say"].as_str()) {
        (Some(tool), _) => Some(format!("to undo it: kavat-ask call {tool} {}", pairs(&undo["args"]))),
        (_, Some(words)) => Some(format!("to undo it: {words}")),
        _ => None,
    }
}

fn tools(stream: &mut UnixStream, words: &[String]) -> Result<(), String> {
    let answer = accepted(serve::ask(stream, &json!({ "op": "tools", "words": words.join(" ") }))?)?;
    let tools = answer["tools"].as_array().cloned().unwrap_or_default();
    if tools.is_empty() {
        return Err("there is no tool for that".into());
    }
    for tool in tools {
        println!("{}  ({})\n    {}", text(&tool["name"]), text(&tool["level"]), text(&tool["description"]));
        let required = tool["parameters"]["required"].as_array().cloned().unwrap_or_default();
        for (name, param) in tool["parameters"]["properties"].as_object().into_iter().flatten() {
            let accepts = match (param["enum"].as_array(), param["minimum"].as_i64(), param["maximum"].as_i64()) {
                (Some(values), _, _) => values.iter().map(text).collect::<Vec<_>>().join(", "),
                (_, Some(min), Some(max)) => format!("{min} to {max}"),
                _ if param["type"] == "boolean" => "true or false".into(),
                _ => "text".into(),
            };
            let optional = if required.iter().any(|required| required == name) { "" } else { ", optional" };
            println!("      {name}: {} ({accepts}{optional})", text(&param["description"]));
        }
    }
    Ok(())
}

/// Shows how a call ended; its exit status is this program's.
fn ended(answer: &Value) -> i32 {
    // what the tool wrote is shown as it came, and nothing in it is acted on
    print!("{}", text(&answer["output"]["stdout"]));
    eprint!("{}", text(&answer["output"]["stderr"]));
    if answer["output"]["truncated"] == true {
        eprintln!("kavat-ask: it wrote more than this; only the first of it is kept");
    }
    if answer["timed_out"] == true {
        eprintln!("kavat-ask: {} took too long and was stopped", text(&answer["tool"]));
        return 124;
    }
    if let Some(way) = way_back(&answer["undo"]) {
        eprintln!("kavat-ask: {way}");
    }
    answer["exit"].as_i64().map_or(1, |exit| exit as i32)
}

fn call(stream: &mut UnixStream, arguments: &[String]) -> Result<i32, String> {
    let Some((tool, pairs)) = arguments.split_first() else {
        return Err("call takes a tool and its arguments: kavat-ask call theme.set mode=dark".into());
    };
    let mut given = Map::new();
    for pair in pairs {
        let Some((name, value)) = pair.split_once('=') else {
            return Err(format!("{pair}: an argument is written name=value"));
        };
        given.insert(name.to_string(), value.into());
    }
    let answer = accepted(serve::ask(stream, &json!({ "op": "call", "tool": tool, "args": given, "client": CLIENT }))?)?;
    if answer["status"] != "confirm" {
        return Ok(ended(&answer));
    }
    // the daemon holds the call until the person has seen what would run and said yes
    eprintln!("{} ({}) would run:\n\n    {}\n\nIt waits for you because {}.", text(&answer["tool"]), text(&answer["level"]), shown(&answer["command"]), text(&answer["why"]));
    if !std::io::stdin().is_terminal() {
        return Err("nobody is at a terminal to say yes: nothing was run".into());
    }
    eprint!("Run it? [y/N] ");
    let _ = std::io::stderr().flush();
    let mut said = String::new();
    let _ = std::io::stdin().lock().read_line(&mut said);
    if !matches!(said.trim(), "y" | "Y" | "yes") {
        return Err("nothing was run".into());
    }
    let confirm = json!({ "op": "confirm", "token": answer["token"], "tool": answer["tool"], "args": answer["args"], "client": CLIENT });
    Ok(ended(&accepted(serve::ask(stream, &confirm)?)?))
}

fn log(stream: &mut UnixStream, count: Option<&String>) -> Result<(), String> {
    let count = match count {
        None => 20,
        Some(count) => count.parse::<usize>().map_err(|_| "log takes how many calls to show: kavat-ask log 50".to_string())?,
    };
    let answer = accepted(serve::ask(stream, &json!({ "op": "log", "n": count }))?)?;
    for entry in answer["entries"].as_array().into_iter().flatten() {
        let ended = match (text(&entry["result"]), entry["exit"].as_i64()) {
            ("ran", Some(0)) => "done".to_string(),
            ("ran", Some(exit)) => format!("failed ({exit})"),
            (other, _) => other.to_string(),
        };
        let confirmed = if entry["confirmed"] == true { ", confirmed" } else { "" };
        println!("{}  {}  {} {}  [{}{confirmed}]  {ended}", text(&entry["time"]), text(&entry["client"]), text(&entry["tool"]), pairs(&entry["args"]), text(&entry["level"]));
        if let Some(way) = way_back(&entry["undo"]) {
            println!("    {way}");
        }
    }
    Ok(())
}

/// Where the brain listens and the model it is asked for: what its settings say, the
/// person's own first, or what the system comes with.
fn brain_settings() -> (String, String) {
    let home = std::env::var("HOME").unwrap_or_default();
    let config = std::env::var("XDG_CONFIG_HOME").ok().filter(|folder| !folder.is_empty()).unwrap_or(format!("{home}/.config"));
    // each setting from the person's file when it is there, and from the system's when not
    let files: Vec<toml::Table> = [format!("{config}/kavat/agent.toml"), "/usr/share/kavat/agent/agent.toml".to_string()]
        .iter()
        .filter_map(|file| std::fs::read_to_string(file).ok()?.parse::<toml::Table>().ok())
        .collect();
    let setting = |section: &str, name: &str| files.iter().find_map(|file| file.get(section)?.get(name).cloned());
    let host = setting("server", "host").and_then(|host| host.as_str().map(str::to_string)).unwrap_or("127.0.0.1".into());
    let port = setting("server", "port").and_then(|port| port.as_integer()).unwrap_or(8765);
    let model = setting("intelligence", "default_model").and_then(|model| model.as_str().map(str::to_string)).unwrap_or("default".into());
    (std::env::var("KAVAT_AGENT").unwrap_or(format!("{host}:{port}")), model)
}

/// The body of an HTTP answer, whole: what follows the headers, with its pieces joined
/// when it came in pieces.
fn body_of(answer: &[u8]) -> Result<(u16, String), String> {
    let split = answer.windows(4).position(|four| four == b"\r\n\r\n").ok_or("the answer was cut short")?;
    let head = String::from_utf8_lossy(&answer[..split]).to_lowercase();
    let status = head.split_whitespace().nth(1).and_then(|status| status.parse().ok()).ok_or("the answer was not HTTP")?;
    let mut rest = &answer[split + 4..];
    if !head.contains("transfer-encoding: chunked") {
        return Ok((status, String::from_utf8_lossy(rest).into_owned()));
    }
    let mut body = Vec::new();
    loop {
        let line = rest.windows(2).position(|two| two == b"\r\n").ok_or("the answer was cut short")?;
        let size = usize::from_str_radix(String::from_utf8_lossy(&rest[..line]).split(';').next().unwrap_or("").trim(), 16).map_err(|_| "the answer was not well formed")?;
        rest = &rest[line + 2..];
        if size == 0 {
            return Ok((status, String::from_utf8_lossy(&body).into_owned()));
        }
        if rest.len() < size + 2 {
            return Err("the answer was cut short".into());
        }
        body.extend_from_slice(&rest[..size]);
        rest = &rest[size + 2..];
    }
}

/// The calls in the daemon's log, the newest last; none when the daemon is not there.
fn logged(count: usize) -> Vec<Value> {
    let entries = || {
        let mut stream = UnixStream::connect(serve::socket_path().ok()?).ok()?;
        serve::ask(&mut stream, &json!({ "op": "log", "n": count })).ok()?["entries"].as_array().cloned()
    };
    entries().unwrap_or_default()
}

/// Where a question that waits for the person is left, by /usr/lib/kavat/agent-confirm.
fn question_folder() -> std::path::PathBuf {
    let run = std::env::var("XDG_RUNTIME_DIR").ok().filter(|folder| !folder.is_empty()).unwrap_or("/run/user/0".into());
    std::path::Path::new(&run).join("kavat-question")
}

/// The question that waits now: the tool, why it waits, and the exact command.
fn question() -> Option<Value> {
    let written = std::fs::read_to_string(question_folder().join("question")).ok()?;
    let mut lines = written.lines();
    Some(json!({ "tool": lines.next()?, "why": lines.next()?, "command": lines.next()? }))
}

/// `kavat-ask answer <word>`: what the person said to the question, or that it is shown.
fn answer(word: &str) -> Result<i32, String> {
    let folder = question_folder();
    if question().is_none() {
        return Err("Kavat is not waiting for an answer".into());
    }
    let written = match word {
        "seen" => std::fs::write(folder.join("seen"), ""),
        "later" => std::fs::remove_file(folder.join("seen")).or(Ok(())),
        // written whole or not at all: the one who waits reads it as soon as it is there
        "allow" | "deny" => std::fs::write(folder.join(".answer"), word).and_then(|()| std::fs::rename(folder.join(".answer"), folder.join("answer"))),
        _ => return Err("answer takes allow, deny, seen or later".into()),
    };
    written.map(|()| 0).map_err(|error| format!("the answer could not be left: {error}"))
}

/// While a request is with the brain, each question that comes up is handed to `show`,
/// and `gone` is called when it is no longer there.
fn watch_questions(show: impl Fn(&Value) + Send + 'static, gone: impl Fn() + Send + 'static) {
    std::thread::spawn(move || {
        let mut showing: Option<Value> = None;
        loop {
            let now = question();
            if now != showing {
                match &now {
                    Some(question) => show(question),
                    None => gone(),
                }
                showing = now;
            }
            std::thread::sleep(std::time::Duration::from_millis(150));
        }
    });
}

/// `kavat-ask status`: whether the brain listens, and the model it is set to use.
fn status() -> i32 {
    let (address, model) = brain_settings();
    let up = TcpStream::connect(&address).is_ok();
    println!("{} {model}", if up { "up" } else { "down" });
    if up { 0 } else { 1 }
}

/// The skills, as the daemon has them now.
fn skills(stream: &mut UnixStream, for_a_program: bool) -> Result<(), String> {
    let answer = accepted(serve::ask(stream, &json!({ "op": "skills" }))?)?;
    if for_a_program {
        println!("{}", answer["skills"]);
        return Ok(());
    }
    for skill in answer["skills"].as_array().into_iter().flatten() {
        let said: Vec<String> = skill["phrases"].as_array().into_iter().flatten().map(|phrase| format!("\"{}\"", text(phrase))).collect();
        let key = if text(&skill["key"]).is_empty() { String::new() } else { format!("  {}", text(&skill["key"])) };
        println!("{}  {}  ({}{}){key}  {}", text(&skill["id"]), text(&skill["name"]), text(&skill["level"]), if skill["own"] == true { ", yours" } else { "" }, said.join(" "));
        for step in skill["steps"].as_array().into_iter().flatten() {
            println!("    {}", shown(&step["command"]));
        }
    }
    for problem in answer["problems"].as_array().into_iter().flatten() {
        eprintln!("kavat-ask: {}", text(problem));
    }
    Ok(())
}

/// Your own folder of skills.
fn own_skills() -> std::path::PathBuf {
    let home = std::env::var("HOME").unwrap_or_default();
    let config = std::env::var("XDG_CONFIG_HOME").ok().filter(|folder| !folder.is_empty()).unwrap_or(format!("{home}/.config"));
    std::path::Path::new(&config).join("kavat/skills")
}

/// The skills the daemon has now, and what it found wrong in the files.
fn known_skills(stream: &mut UnixStream) -> Result<(Vec<Value>, Vec<String>), String> {
    let answer = accepted(serve::ask(stream, &json!({ "op": "skills" }))?)?;
    let problems = answer["problems"].as_array().into_iter().flatten().map(|problem| text(problem).to_string()).collect();
    Ok((answer["skills"].as_array().cloned().unwrap_or_default(), problems))
}

/// `kavat-ask skills pin <name> on|off`: kept in ~/.config/kavat/skills.toml.
fn pin(stream: &mut UnixStream, name: &str, state: &str) -> Result<(), String> {
    let pinned = match state {
        "on" => true,
        "off" => false,
        _ => return Err("pin takes on or off".into()),
    };
    if !known_skills(stream)?.0.iter().any(|skill| skill["id"] == name) {
        return Err(format!("there is no skill called {name}"));
    }
    let file = own_skills().with_extension("toml");
    let mut kept = std::fs::read_to_string(&file).ok().and_then(|text| text.parse::<toml::Table>().ok()).unwrap_or_default();
    let pins = kept.entry("pinned").or_insert(toml::Value::Table(toml::Table::new()));
    pins.as_table_mut().ok_or(format!("{}: pinned is not a table", file.display()))?.insert(name.to_string(), pinned.into());
    let problem = |error: std::io::Error| format!("{}: {error}", file.display());
    std::fs::create_dir_all(file.parent().unwrap_or(&file)).map_err(problem)?;
    std::fs::write(&file, kept.to_string()).map_err(problem)
}

/// `kavat-ask skills new`: a skill of your own, written only if the daemon takes it.
fn new_skill(stream: &mut UnixStream, name: &str, phrase: &str, steps: &str) -> Result<(), String> {
    let id: String = name.to_lowercase().chars().map(|c| if c.is_ascii_alphanumeric() { c } else { '-' }).collect();
    let id = id.split('-').filter(|part| !part.is_empty()).collect::<Vec<_>>().join("-");
    if id.is_empty() {
        return Err("a skill has a name, with letters or digits".into());
    }
    let file = own_skills().join(format!("{id}.toml"));
    if file.exists() {
        return Err(format!("you already have a skill called {id}: {}", file.display()));
    }
    let steps: Vec<toml::Value> = steps.split(';').map(str::trim).filter(|step| !step.is_empty()).map(Into::into).collect();
    let mut skill = toml::Table::new();
    skill.insert("name".into(), name.trim().into());
    skill.insert("steps".into(), steps.into());
    if !phrase.trim().is_empty() {
        skill.insert("phrase".into(), phrase.trim().into());
    }
    skill.insert("pinned".into(), true.into());
    let problem = |error: std::io::Error| format!("{}: {error}", file.display());
    std::fs::create_dir_all(own_skills()).map_err(problem)?;
    std::fs::write(&file, skill.to_string()).map_err(problem)?;
    // the daemon reads it as it will each time: what it finds wrong is said, and the file goes
    let wrong = known_skills(stream)?.1.into_iter().find(|problem| problem.starts_with(&file.display().to_string()));
    if let Some(wrong) = wrong {
        let _ = std::fs::remove_file(&file);
        return Err(wrong.split_once(": ").map_or(wrong.clone(), |(_, why)| why.to_string()));
    }
    println!("{id}");
    Ok(())
}

/// `kavat-ask skills delete <name>`: one of your own; the system's are not yours to delete.
fn delete_skill(name: &str) -> Result<(), String> {
    if name.is_empty() || !name.chars().all(|c| c.is_ascii_lowercase() || c.is_ascii_digit() || c == '-') {
        return Err(format!("there is no skill of yours called {name}"));
    }
    let file = own_skills().join(format!("{name}.toml"));
    std::fs::remove_file(&file).map_err(|_| format!("there is no skill of yours called {name}"))
}

/// The keys of a skill as Hyprland names them, and as its list of shortcuts counts them:
/// "Super+F9" is "SUPER + F9", with 64 for Super. Nothing when they are not keys.
fn desktop_keys(written: &str) -> Option<(String, u64, String)> {
    let mut parts: Vec<&str> = written.split('+').map(str::trim).collect();
    let key = parts.pop().filter(|key| !key.is_empty() && key.chars().all(|c| c.is_ascii_alphanumeric() || c == '_'))?;
    let key = match key.to_lowercase().as_str() {
        "enter" => "Return".to_string(),
        "esc" => "Escape".to_string(),
        _ => key.to_string(),
    };
    let (mut names, mut mask) = (Vec::new(), 0);
    for part in parts {
        let (name, bit) = match part.to_lowercase().as_str() {
            "super" => ("SUPER", 64),
            "shift" => ("SHIFT", 1),
            "ctrl" | "control" => ("CTRL", 4),
            "alt" => ("ALT", 8),
            _ => return None,
        };
        names.push(name);
        mask |= bit;
    }
    names.push(&key);
    Some((names.join(" + "), mask, key.to_lowercase()))
}

/// What Hyprland answers to hyprctl; nothing when it does not. Outside the session, where
/// nothing names the Hyprland to ask, the first one is asked.
fn hyprctl(arguments: &[&str]) -> Option<Vec<u8>> {
    let mut asked = Command::new("hyprctl");
    if std::env::var_os("HYPRLAND_INSTANCE_SIGNATURE").is_none_or(|signature| signature.is_empty()) {
        asked.args(["--instance", "0"]);
    }
    let ended = asked.args(arguments).stderr(Stdio::null()).output().ok()?;
    ended.status.success().then_some(ended.stdout)
}

/// `kavat-ask skills sync`: the hours of the skills, as timers, and their keys, written where Hyprland's configuration
/// reads them, ~/.config/hypr/skills.lua, and read by it at once. A skill's key that the
/// desktop already has stays the desktop's: the system's own skills name such keys only to
/// say which shortcut does the same.
fn skill_keys(stream: &mut UnixStream) -> Result<Vec<String>, String> {
    let skills = known_skills(stream)?.0;
    skill_hours(&skills);
    // Hyprland's own list of its shortcuts. Asked from outside the session, where nothing
    // says which Hyprland, it is the first one's; with none to ask, the keys are left as
    // they are: giving them out blind would hand a skill a key the desktop has.
    let binds = hyprctl(&["binds", "-j"]).and_then(|said| serde_json::from_slice::<Value>(&said).ok());
    let Some(binds) = binds.as_ref().and_then(Value::as_array) else {
        return Ok(vec!["the desktop is not there to be given the skills' keys: it takes them at the next login".into()]);
    };
    let mut taken: Vec<(u64, String)> = binds.iter().map(|bind| (bind["modmask"].as_u64().unwrap_or(0), text(&bind["key"]).to_lowercase())).collect();
    let home = std::env::var("HOME").unwrap_or_default();
    let config = std::env::var("XDG_CONFIG_HOME").ok().filter(|folder| !folder.is_empty()).unwrap_or(format!("{home}/.config"));
    let file = std::path::PathBuf::from(config).join("hypr/skills.lua");
    let before = std::fs::read_to_string(&file).unwrap_or_default();
    // the keys this file gave a skill the last time are the desktop's through it, and free here
    for keys in before.lines().filter_map(|line| line.trim_start().strip_prefix("[\"")?.split_once("\"]").map(|(keys, _)| keys)) {
        if let Some((_, mask, key)) = desktop_keys(keys) {
            if let Some(at) = taken.iter().position(|held| *held == (mask, key.clone())) {
                taken.remove(at);
            }
        }
    }
    let (mut lines, mut refused) = (Vec::new(), Vec::new());
    for skill in skills {
        let (id, written) = (text(&skill["id"]), text(&skill["key"]));
        if written.is_empty() || !id.chars().all(|c| c.is_ascii_lowercase() || c.is_ascii_digit() || c == '-') {
            continue;
        }
        match desktop_keys(written) {
            Some((keys, mask, key)) if !taken.contains(&(mask, key.clone())) => {
                taken.push((mask, key));
                lines.push(format!("    [\"{keys}\"] = \"{id}\",\n"));
            }
            Some(_) if skill["own"] == true => refused.push(format!("{written} is already a key of the desktop's: {id} is not given it")),
            Some(_) => (),
            None => refused.push(format!("{written} are not keys, as Super+F9 is: {id} has none")),
        }
    }
    let wanted = format!("-- Written by kavat-ask: the keys of the skills. Change a skill's own file, not this one.\nreturn {{\n{}}}\n", lines.concat());
    if before != wanted && !(lines.is_empty() && !file.exists()) {
        let problem = |error: std::io::Error| format!("{}: {error}", file.display());
        std::fs::create_dir_all(file.parent().unwrap_or(&file)).map_err(problem)?;
        std::fs::write(&file, wanted).map_err(problem)?;
        let _ = hyprctl(&["reload"]);
    }
    Ok(refused)
}

/// The hours of the skills, as timers of the session: a file for each in
/// ~/.config/systemd/user, kavat-skill-<name>-<hour>.timer, which starts the skill through
/// kavat-skill@.service. The ones no skill asks for any more are stopped and deleted.
fn skill_hours(skills: &[Value]) {
    let home = std::env::var("HOME").unwrap_or_default();
    let config = std::env::var("XDG_CONFIG_HOME").ok().filter(|folder| !folder.is_empty()).unwrap_or(format!("{home}/.config"));
    let folder = std::path::PathBuf::from(config).join("systemd/user");
    let wants = folder.join("timers.target.wants");
    let mut wanted: Vec<(String, String)> = Vec::new();
    for skill in skills {
        let (id, name) = (text(&skill["id"]), text(&skill["name"]).replace(['\n', '%'], " "));
        if !id.chars().all(|c| c.is_ascii_lowercase() || c.is_ascii_digit() || c == '-') {
            continue;
        }
        for hour in skill["when"].as_array().into_iter().flatten().map(text).filter(|event| event.contains(':')) {
            let unit = format!("kavat-skill-{id}-{}.timer", hour.replace(':', ""));
            let timer = format!(
                "# Written by kavat-ask: change the skill's own file, not this one.\n[Unit]\nDescription=Kavat's skill {name}, at {hour}\n\n[Timer]\nOnCalendar=*-*-* {hour}:00\nUnit=kavat-skill@{id}.service\n\n[Install]\nWantedBy=timers.target\n"
            );
            wanted.push((unit, timer));
        }
    }
    let systemctl = |arguments: &[&str]| {
        let _ = Command::new("systemctl").arg("--user").args(arguments).stdout(Stdio::null()).stderr(Stdio::null()).status();
    };
    let there: Vec<String> = std::fs::read_dir(&folder)
        .into_iter()
        .flatten()
        .flatten()
        .filter_map(|entry| entry.file_name().into_string().ok())
        .filter(|name| name.starts_with("kavat-skill-") && name.ends_with(".timer"))
        .collect();
    let gone: Vec<&String> = there.iter().filter(|name| !wanted.iter().any(|(unit, _)| unit == *name)).collect();
    let new: Vec<&(String, String)> = wanted.iter().filter(|(unit, timer)| std::fs::read_to_string(folder.join(unit)).unwrap_or_default() != *timer).collect();
    if gone.is_empty() && new.is_empty() {
        return;
    }
    for unit in &gone {
        systemctl(&["stop", unit.as_str()]);
        let _ = std::fs::remove_file(folder.join(unit));
        let _ = std::fs::remove_file(wants.join(unit));
    }
    let _ = std::fs::create_dir_all(&wants);
    for (unit, timer) in &new {
        let _ = std::fs::write(folder.join(unit), timer);
        let _ = std::fs::remove_file(wants.join(unit));
        let _ = std::os::unix::fs::symlink(folder.join(unit), wants.join(unit));
    }
    systemctl(&["daemon-reload"]);
    for (unit, _) in &new {
        systemctl(&["restart", unit.as_str()]);
    }
}

/// One line of a skill's own file, `key` or `when`, changed or taken out; the rest of the
/// file, which is the person's, stays as they wrote it. What the file was is given back.
fn skill_line(name: &str, field: &str, value: &str) -> Result<(std::path::PathBuf, String), String> {
    let file = own_skills().join(format!("{name}.toml"));
    let plain = !name.is_empty() && name.chars().all(|c| c.is_ascii_lowercase() || c.is_ascii_digit() || c == '-');
    let kept = std::fs::read_to_string(&file).ok().filter(|_| plain).ok_or(format!("there is no skill of yours called {name}"))?;
    let mut lines: Vec<String> = kept.lines().filter(|line| !line.trim_start().strip_prefix(field).is_some_and(|rest| rest.trim_start().starts_with('='))).map(str::to_string).collect();
    if !value.is_empty() {
        lines.push(format!("{field} = {}", toml::Value::from(value)));
    }
    std::fs::write(&file, lines.join("\n") + "\n").map_err(|error| format!("{}: {error}", file.display()))?;
    Ok((file, kept))
}

/// `kavat-ask skills at <name> <when>`: what launches one of your own by itself.
fn skill_at(stream: &mut UnixStream, name: &str, when: &str) -> Result<(), String> {
    let when = if when.trim().is_empty() { String::new() } else { kavatd::skills::trigger(when)? };
    let (file, kept) = skill_line(name, "when", &when)?;
    // the daemon reads it as it will each time: what it finds wrong is said, and the file is as it was
    let wrong = known_skills(stream)?.1.into_iter().find(|problem| problem.starts_with(&file.display().to_string()));
    if let Some(wrong) = wrong {
        let _ = std::fs::write(&file, kept);
        return Err(wrong.split_once(": ").map_or(wrong.clone(), |(_, why)| why.to_string()));
    }
    skill_keys(stream).map(|_| ())
}

/// `kavat-ask skills happened <what>`: the skills that login, or a mode, launches.
fn happened(stream: &mut UnixStream, what: &str) -> Result<(), String> {
    let event = kavatd::skills::trigger(what)?;
    for skill in known_skills(stream)?.0 {
        if skill["when"].as_array().into_iter().flatten().any(|when| text(when) == event) {
            match launched(json!({ "name": skill["id"] })) {
                Some(Ok(said)) => println!("{said}"),
                Some(Err(problem)) => eprintln!("kavat-ask: {problem}"),
                None => (),
            }
        }
    }
    Ok(())
}

/// `kavat-ask skills key <name> <keys>`: the key of one of your own, kept in its file.
fn skill_key(stream: &mut UnixStream, name: &str, keys: &str) -> Result<(), String> {
    let keys = keys.trim();
    if !keys.is_empty() && desktop_keys(keys).is_none() {
        return Err(format!("{keys} are not keys, as Super+F9 is"));
    }
    skill_line(name, "key", keys)?;
    let said = skill_keys(stream)?;
    if let Some(later) = said.iter().find(|said| said.starts_with("the desktop is not there")) {
        eprintln!("kavat-ask: {later}");
    }
    match said.into_iter().find(|refused| refused.ends_with(&format!(": {name} is not given it"))) {
        Some(refused) => {
            // keys it cannot have are not left written in its file
            let _ = skill_line(name, "key", "");
            Err(refused)
        }
        None => Ok(()),
    }
}

/// Whether the person agrees to a skill that waits: asked at the terminal when there is
/// one, and otherwise by the system's question, where they are.
fn person_agrees(held: &Value) -> bool {
    let commands: Vec<String> = held["commands"].as_array().into_iter().flatten().map(shown).collect();
    if std::io::stdin().is_terminal() && std::io::stderr().is_terminal() {
        eprint!("{} would run:\n\n    {}\n\nIt waits for you because {}.\nRun it? [y/N] ", text(&held["name"]), commands.join("\n    "), text(&held["why"]));
        let _ = std::io::stderr().flush();
        let mut said = String::new();
        let _ = std::io::stdin().lock().read_line(&mut said);
        return matches!(said.trim(), "y" | "Y" | "yes");
    }
    let program = std::env::var("KAVATD_ASK_PERSON").unwrap_or_else(|_| "/usr/lib/kavat/agent-confirm".to_string());
    let asked = Command::new(program).arg(text(&held["name"])).arg(text(&held["why"])).arg("--written").arg(commands.join(" && ")).stdin(Stdio::null()).stdout(Stdio::null()).status();
    asked.map(|status| status.success()).unwrap_or(false)
}

/// A skill, launched by its name or by a phrase: what it wrote, or where it stopped.
/// None when there is no such skill, or no daemon to ask.
fn launched(by: Value) -> Option<Result<String, String>> {
    let mut stream = UnixStream::connect(serve::socket_path().ok()?).ok()?;
    let mut request = by;
    request["op"] = "skill".into();
    request["client"] = CLIENT.into();
    let answer = serve::ask(&mut stream, &request).ok()?;
    if answer["status"] == "no skill" {
        return None;
    }
    let ended = |stream: &mut UnixStream, answer: Value| -> Result<String, String> {
        let mut answer = accepted(answer)?;
        let name = text(&answer["name"]).to_string();
        if answer["status"] == "confirm" {
            if !person_agrees(&answer) {
                return Err(format!("{name} was not run: you said no"));
            }
            let confirm = json!({ "op": "confirm", "token": answer["token"], "tool": answer["tool"], "client": CLIENT });
            answer = accepted(serve::ask(stream, &confirm)?)?;
        }
        let steps = answer["steps"].as_array().cloned().unwrap_or_default();
        if answer["exit"] != 0 {
            let last = steps.last().cloned().unwrap_or(Value::Null);
            let why = [text(&last["output"]["stderr"]), text(&last["output"]["stdout"]), text(&last["error"])].into_iter().find(|said| !said.trim().is_empty()).unwrap_or("it failed").trim().to_string();
            return Err(format!("{name} stopped at {}: {why}", text(&answer["stopped_at"])));
        }
        let wrote: Vec<&str> = steps.iter().map(|step| text(&step["output"]["stdout"]).trim()).filter(|wrote| !wrote.is_empty()).collect();
        Ok(if wrote.is_empty() { format!("{name}: done.") } else { wrote.join("\n") })
    };
    Some(ended(&mut stream, answer))
}

/// What is said in the person's own words: a skill's phrase, word for word, runs the
/// skill, without the model; anything else goes to the brain.
fn answered(request: &str) -> Result<String, String> {
    match launched(json!({ "phrase": request })) {
        Some(ended) => ended,
        None => asked(request),
    }
}

/// For a program: the answer, or what went wrong, and the calls the daemon ran meanwhile,
/// each with its tool, its arguments, its level and how it ended.
fn say_for_a_program(answered: &dyn Fn() -> Result<String, String>) -> i32 {
    let before = logged(1).pop();
    // a question that comes up meanwhile is a line of its own, for the program to show
    watch_questions(|question| println!("{}", json!({ "asks": question })), || println!("{}", json!({ "asks": false })));
    let (answer, problem) = match answered() {
        Ok(answer) => (answer, Value::Null),
        Err(problem) => (String::new(), problem.into()),
    };
    let mut after = logged(20);
    // what was there before the request is not this request's
    if let Some(at) = before.and_then(|last| after.iter().rposition(|entry| *entry == last)) {
        after.drain(..=at);
    }
    let calls: Vec<Value> = after
        .iter()
        .map(|entry| json!({ "tool": entry["tool"], "args": entry["args"], "level": entry["level"], "result": entry["result"], "exit": entry["exit"], "confirmed": entry["confirmed"] }))
        .collect();
    println!("{}", json!({ "answer": answer, "error": problem, "calls": calls }));
    0
}

/// What the person wants, in their own words, to Kavat's brain; what it answers, shown.
fn say(request: &str) -> Result<i32, String> {
    // at a terminal the question is asked here, as `kavat-ask call` asks it
    if std::io::stdin().is_terminal() && std::io::stderr().is_terminal() {
        let here = |question: &Value| {
            let _ = answer("seen");
            eprint!("{} would run:\n\n    {}\n\nIt waits for you because {}.\nRun it? [y/N] ", text(&question["tool"]), text(&question["command"]), text(&question["why"]));
            let _ = std::io::stderr().flush();
            let mut said = String::new();
            let _ = std::io::stdin().lock().read_line(&mut said);
            let _ = answer(if matches!(said.trim(), "y" | "Y" | "yes") { "allow" } else { "deny" });
        };
        watch_questions(here, || ());
    }
    println!("{}", answered(request)?);
    Ok(0)
}

/// What the brain answers to a request.
fn asked(request: &str) -> Result<String, String> {
    let (address, model) = brain_settings();
    let not_there = |error: std::io::Error| format!("Kavat is not listening on {address} ({error}): systemctl --user start kavat-agent");
    let mut stream = TcpStream::connect(&address).map_err(not_there)?;
    let body = json!({ "model": model, "messages": [{ "role": "user", "content": request }], "stream": false }).to_string();
    let asked = format!("POST /v1/chat/completions HTTP/1.1\r\nHost: {address}\r\nContent-Type: application/json\r\nContent-Length: {}\r\nConnection: close\r\n\r\n{body}", body.len());
    stream.write_all(asked.as_bytes()).map_err(|error| format!("Kavat stopped listening: {error}"))?;
    // a model that is being loaded, and a question on the desktop, both take their time
    let _ = stream.set_read_timeout(Some(std::time::Duration::from_secs(300)));
    let mut answer = Vec::new();
    stream.read_to_end(&mut answer).map_err(|error| format!("Kavat did not answer: {error}"))?;
    let (status, body) = body_of(&answer)?;
    let said: Value = serde_json::from_str(&body).unwrap_or(Value::Null);
    if status != 200 {
        let why = said["detail"].as_str().or(said["error"]["message"].as_str()).map_or(body.trim().to_string(), str::to_string);
        return Err(format!("Kavat could not answer ({status}): {why}"));
    }
    Ok(text(&said["choices"][0]["message"]["content"]).trim().to_string())
}

fn run(arguments: &[String]) -> Result<i32, String> {
    let words: Vec<&str> = arguments.iter().map(String::as_str).collect();
    if matches!(words.as_slice(), [] | ["--help" | "-h" | "help"]) {
        println!("{USAGE}");
        return Ok(0);
    }
    // anything that is not one of its own words is what the person wants, in theirs
    if words == ["status"] {
        return Ok(status());
    }
    if let ["answer", word] = words.as_slice() {
        return answer(word);
    }
    if let ["--json", "--skill", name] = words.as_slice() {
        let by_name = || launched(json!({ "name": name })).unwrap_or(Err(format!("there is no skill called {name}")));
        return Ok(say_for_a_program(&by_name));
    }
    if words[0] == "--json" {
        let request = arguments[1..].join(" ");
        return Ok(say_for_a_program(&|| answered(&request)));
    }
    if let ["skill", name] = words.as_slice() {
        println!("{}", launched(json!({ "name": name })).unwrap_or(Err(format!("there is no skill called {name}: kavat-ask skills lists them")))?);
        return Ok(0);
    }
    if !matches!(words[0], "tools" | "call" | "log" | "skills") {
        return say(&arguments.join(" "));
    }
    let path = serve::socket_path()?;
    // what the session asks for as it starts waits for the daemon, which starts with it
    let patient = matches!(words.as_slice(), ["skills", "sync"] | ["skills", "happened", _]);
    let mut tries = if patient { 30 } else { 1 };
    let mut stream = loop {
        match UnixStream::connect(&path) {
            Ok(stream) => break stream,
            Err(error) if tries <= 1 => return Err(format!("kavatd is not listening on {}: {error}", path.display())),
            Err(_) => std::thread::sleep(std::time::Duration::from_millis(500)),
        }
        tries -= 1;
    };
    match words.as_slice() {
        ["tools", ..] => tools(&mut stream, &arguments[1..]).map(|()| 0),
        ["call", ..] => call(&mut stream, &arguments[1..]),
        ["skills"] => skills(&mut stream, false).map(|()| 0),
        ["skills", "--json"] => skills(&mut stream, true).map(|()| 0),
        ["skills", "pin", name, state] => pin(&mut stream, name, state).map(|()| 0),
        ["skills", "new", name, phrase, steps] => new_skill(&mut stream, name, phrase, steps).map(|()| 0),
        ["skills", "delete", name] => delete_skill(name).and_then(|()| skill_keys(&mut stream)).map(|_| 0),
        ["skills", "key", name, keys] => skill_key(&mut stream, name, keys).map(|()| 0),
        ["skills", "at", name, when] => skill_at(&mut stream, name, when).map(|()| 0),
        ["skills", "happened", what] => happened(&mut stream, what).map(|()| 0),
        ["skills", "sync"] => skill_keys(&mut stream).map(|refused| {
            refused.iter().for_each(|refused| eprintln!("kavat-ask: {refused}"));
            0
        }),
        ["log", "--json"] | ["log", "--json", _] => {
            let count = arguments.get(2).and_then(|count| count.parse().ok()).unwrap_or(20);
            println!("{}", Value::Array(logged(count)));
            Ok(0)
        }
        ["log"] | ["log", _] => log(&mut stream, arguments.get(1)).map(|()| 0),
        _ => Err(USAGE.into()),
    }
}

fn main() {
    let arguments: Vec<String> = std::env::args().skip(1).collect();
    match run(&arguments) {
        Ok(status) => std::process::exit(status),
        Err(problem) => {
            eprintln!("kavat-ask: {problem}");
            std::process::exit(1);
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn a_skills_keys_are_the_desktops() {
        assert_eq!(desktop_keys("Super+F9"), Some(("SUPER + F9".into(), 64, "f9".into())));
        assert_eq!(desktop_keys("Ctrl + Shift + enter"), Some(("CTRL + SHIFT + Return".into(), 5, "return".into())));
        assert_eq!(desktop_keys("Print"), Some(("Print".into(), 0, "print".into())));
        assert_eq!(desktop_keys("Hyper+a"), None);
        assert_eq!(desktop_keys("Super+"), None);
        assert_eq!(desktop_keys("Super+a\"] = 1, [\""), None);
    }

    #[test]
    fn an_answer_is_read_whole_or_in_pieces() {
        let whole = b"HTTP/1.1 200 OK\r\nContent-Length: 2\r\n\r\n{}";
        assert_eq!(body_of(whole).unwrap(), (200, "{}".to_string()));
        let pieces = b"HTTP/1.1 503 No\r\nTransfer-Encoding: chunked\r\n\r\n3\r\n{\"a\r\n4;x=1\r\n\":1}\r\n0\r\n\r\n";
        assert_eq!(body_of(pieces).unwrap(), (503, "{\"a\":1}".to_string()));
        assert!(body_of(b"HTTP/1.1 200 OK\r\nTransfer-Encoding: chunked\r\n\r\n9\r\n{}").is_err());
        assert!(body_of(b"nothing").is_err());
    }
}
