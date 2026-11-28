//! Skills: actions already defined, which run without the model.
//!
//! A skill is a TOML file: the system's in /usr/share/kavat/agent/skills, the person's own
//! in ~/.config/kavat/skills, where a file of the same name stands in for the system's.
//!
//! ```toml
//! name   = "Start stream"
//! steps  = ["apps.open obs", "mode.set gamer"]
//! phrase = "start stream"
//! key    = "Super+F9"
//! when   = "mode gamer"
//! needs  = ["obs-studio"]
//! pinned = true
//! ```
//!
//! A step is a call of one of the daemon's tools, written as it is typed after
//! `kavat-ask call`: the tool, then `name=value` for each argument. A value alone, as in
//! `mode.set gamer`, goes to the one argument the tool requires. The steps are checked
//! against the tools when the skill is read, run by the daemon one after another, each
//! through the same gate and into the same log as any call, and stop at the first that
//! fails. A skill's level is the highest of its steps': it asks first when one of them
//! would. `phrase` is what, said or typed word for word, launches it; `key` is a key
//! of the desktop's that does, and `when` what launches it by itself: `login`, `mode` and
//! a mode's name for when that mode is entered, or an hour of every day, as `08:30`; one,
//! or a list of them. `kavat-ask` gives the keys to Hyprland and the hours to timers of
//! the session. `needs` names the packages it cannot do without: launched with one of
//! them missing, its first steps are `packages.install` for each, so it asks first, with
//! `kav install` and the package in the question. `pinned` puts its button on Kavat's panel;
//! the person's `~/.config/kavat/skills.toml`, beside their folder of skills, says
//! otherwise for any skill, the system's too: `[pinned]`, then `open-browser = false`.

use crate::registry::{Arguments, Level, Registry};
use serde::Deserialize;
use serde_json::{Map, Value, json};
use std::path::PathBuf;

/// The most steps a skill has.
const STEPS: usize = 12;

#[derive(Deserialize)]
#[serde(untagged)]
enum Phrases {
    One(String),
    Many(Vec<String>),
}

impl Default for Phrases {
    fn default() -> Phrases {
        Phrases::Many(Vec::new())
    }
}

#[derive(Deserialize)]
#[serde(deny_unknown_fields)]
struct Declared {
    name: String,
    #[serde(default)]
    description: String,
    steps: Vec<String>,
    #[serde(default)]
    phrase: Phrases,
    #[serde(default)]
    key: String,
    #[serde(default)]
    when: Phrases,
    #[serde(default)]
    needs: Vec<String>,
    #[serde(default)]
    pinned: bool,
}

#[derive(Debug, Clone, PartialEq)]
pub struct Step {
    pub tool: String,
    pub arguments: Arguments,
}

#[derive(Debug)]
pub struct Skill {
    /// The file's name without its ending: what a skill is asked for by.
    pub id: String,
    pub name: String,
    pub description: String,
    pub steps: Vec<Step>,
    pub level: Level,
    pub phrases: Vec<String>,
    pub key: String,
    /// What launches it by itself: `login`, `mode gamer`, `08:30`.
    pub when: Vec<String>,
    pub needs: Vec<String>,
    pub pinned: bool,
    /// The person's own, and not one the system comes with.
    pub own: bool,
}

/// A text as phrases are compared: its words in small letters, one space between them.
pub fn plain(text: &str) -> String {
    let spaced: String = text.chars().map(|c| if c.is_alphanumeric() { c.to_ascii_lowercase() } else { ' ' }).collect();
    spaced.split_whitespace().collect::<Vec<_>>().join(" ")
}

/// What launches a skill by itself, as it is compared: `login`, `mode gamer`, `08:30`.
pub fn trigger(written: &str) -> Result<String, String> {
    let words: Vec<String> = written.split_whitespace().map(str::to_lowercase).collect();
    let words: Vec<&str> = words.iter().map(String::as_str).collect();
    match words.as_slice() {
        ["login"] => Ok("login".into()),
        ["mode", mode] if !mode.is_empty() && mode.chars().all(|c| c.is_ascii_lowercase() || c.is_ascii_digit() || c == '-') => Ok(format!("mode {mode}")),
        [hour] => {
            let time = hour.split_once(':').and_then(|(hours, minutes)| Some((hours.parse::<u8>().ok()?, minutes.parse::<u8>().ok()?, minutes.len())));
            match time {
                Some((hours, minutes, 2)) if hours < 24 && minutes < 60 => Ok(format!("{hours:02}:{minutes:02}")),
                _ => Err(format!("{written}: a skill launches by itself at login, at mode and a mode's name, or at an hour, as 08:30")),
            }
        }
        _ => Err(format!("{written}: a skill launches by itself at login, at mode and a mode's name, or at an hour, as 08:30")),
    }
}

/// One step as it is written, checked against its tool.
fn step(written: &str, registry: &Registry) -> Result<Step, String> {
    let mut words = written.split_whitespace();
    let name = words.next().ok_or("a step is empty")?;
    let tool = registry.get(name)?;
    if tool.level == Level::Privileged {
        return Err(format!("{name} is privileged: a skill cannot have it as a step"));
    }
    let mut given: Map<String, Value> = Map::new();
    // the argument the words that follow belong to
    let mut last: Option<String> = None;
    for word in words {
        let named = word.split_once('=').filter(|(argument, _)| tool.params.iter().any(|param| param.name == *argument));
        match (named, &last) {
            (Some((argument, value)), _) => {
                given.insert(argument.to_string(), value.into());
                last = Some(argument.to_string());
            }
            (None, Some(argument)) => {
                let so_far = given[argument].as_str().unwrap_or("").to_string();
                given.insert(argument.clone(), format!("{so_far} {word}").into());
            }
            (None, None) => {
                // a value alone: the one argument the tool requires, or the one it has
                let required: Vec<_> = tool.params.iter().filter(|param| !param.optional).collect();
                let argument = match (required.as_slice(), tool.params.as_slice()) {
                    ([one], _) => one.name.clone(),
                    (_, [one]) => one.name.clone(),
                    _ => return Err(format!("{written}: say which argument of {name} {word} is, as name=value")),
                };
                given.insert(argument.clone(), word.into());
                last = Some(argument);
            }
        }
    }
    let arguments = tool.check(&given).map_err(|problem| format!("{written}: {problem}"))?;
    Ok(Step { tool: tool.name.clone(), arguments })
}

impl Skill {
    pub fn parse(id: &str, text: &str, own: bool, registry: &Registry) -> Result<Skill, String> {
        if id.is_empty() || !id.chars().all(|c| c.is_ascii_lowercase() || c.is_ascii_digit() || c == '-') {
            return Err("a skill's file is named with small letters, digits and -".into());
        }
        let declared: Declared = toml::from_str(text).map_err(|error| error.to_string().trim_end().to_string())?;
        if declared.name.trim().is_empty() || declared.name.len() > 60 {
            return Err("a skill has a name, of up to 60 characters".into());
        }
        if declared.steps.is_empty() || declared.steps.len() > STEPS {
            return Err(format!("a skill has from 1 to {STEPS} steps"));
        }
        let steps = declared.steps.iter().map(|written| step(written, registry)).collect::<Result<Vec<_>, _>>()?;
        let level = steps.iter().filter_map(|step| registry.get(&step.tool).ok()).map(|tool| tool.level).max().unwrap_or(Level::Read);
        let phrases = match declared.phrase {
            Phrases::One(phrase) => vec![phrase],
            Phrases::Many(phrases) => phrases,
        };
        if phrases.iter().any(|phrase| plain(phrase).is_empty()) {
            return Err("a phrase has words".into());
        }
        let package = |name: &String| !name.is_empty() && name.len() <= 80 && !name.starts_with('-') && name.chars().all(|c| c.is_ascii_alphanumeric() || "@._+-".contains(c));
        if declared.needs.len() > 8 || !declared.needs.iter().all(package) {
            return Err("needs is up to 8 names of packages".into());
        }
        let when = match declared.when {
            Phrases::One(one) => vec![one],
            Phrases::Many(many) => many,
        };
        let when = when.iter().map(|written| trigger(written)).collect::<Result<Vec<_>, _>>()?;
        // entering a mode cannot be what changes the mode: it would never end
        if when.iter().any(|event| event.starts_with("mode ")) && steps.iter().any(|step| step.tool == "mode.set") {
            return Err("a skill that a mode launches cannot change the mode".into());
        }
        Ok(Skill { id: id.into(), name: declared.name.trim().into(), description: declared.description, steps, level, phrases, key: declared.key, when, needs: declared.needs, pinned: declared.pinned, own })
    }

    /// The skill with a step before its own for each package it needs that is not
    /// installed: it is asked about as a whole, with those among its commands.
    pub fn needing(mut self, missing: &[String], registry: &Registry) -> Skill {
        let Ok(install) = registry.get("packages.install") else {
            return self;
        };
        let steps: Vec<Step> = missing
            .iter()
            .filter_map(|package| install.check(&Map::from_iter([("name".to_string(), Value::from(package.as_str()))])).ok())
            .map(|arguments| Step { tool: install.name.clone(), arguments })
            .collect();
        if !steps.is_empty() {
            self.level = self.level.max(install.level);
            self.steps.splice(0..0, steps);
        }
        self
    }

    /// The steps as data: what is compared between a question and its yes, so that a
    /// skill that changed meanwhile is asked about again.
    pub fn print(&self) -> Arguments {
        let steps: Vec<Value> = self.steps.iter().map(|step| json!([step.tool, step.arguments])).collect();
        Arguments::from([("steps".to_string(), Value::Array(steps))])
    }

    /// The skill as a client is told of it, each step with the exact command it runs.
    pub fn describe(&self, registry: &Registry) -> Value {
        let steps: Vec<Value> = self
            .steps
            .iter()
            .map(|step| json!({ "tool": step.tool, "args": step.arguments, "command": registry.get(&step.tool).map(|tool| tool.command(&step.arguments)).unwrap_or_default() }))
            .collect();
        json!({
            "id": self.id, "name": self.name, "description": self.description, "level": self.level.word(), "steps": steps,
            "phrases": self.phrases, "key": self.key, "when": self.when, "needs": self.needs, "pinned": self.pinned, "own": self.own,
        })
    }
}

/// The packages among some that are not installed, by pacman's word; where pacman cannot
/// be asked, none is said to be missing.
pub fn missing(needs: &[String]) -> Vec<String> {
    let installed = |package: &String| {
        let asked = std::process::Command::new("pacman").args(["-Qq", "--", package]).stdout(std::process::Stdio::null()).stderr(std::process::Stdio::null()).status();
        asked.map_or(true, |ended| ended.success())
    };
    needs.iter().filter(|package| !installed(package)).cloned().collect()
}

/// The skills of some folders, each folder with whether it is the person's own, in the
/// order of their names; a later folder's file stands in for an earlier one's of the same
/// name. A skill that is wrong is left out and said, and the rest stay.
pub fn load(folders: &[(PathBuf, bool)], registry: &Registry) -> (Vec<Skill>, Vec<String>) {
    let mut skills: Vec<Skill> = Vec::new();
    let mut problems = Vec::new();
    for (folder, own) in folders {
        let Ok(entries) = std::fs::read_dir(folder) else { continue };
        let mut files: Vec<PathBuf> = entries.filter_map(|entry| Some(entry.ok()?.path())).filter(|path| path.extension().is_some_and(|ending| ending == "toml")).collect();
        files.sort();
        for path in files {
            let id = path.file_stem().and_then(|stem| stem.to_str()).unwrap_or("");
            let read = std::fs::read_to_string(&path).map_err(|error| error.to_string()).and_then(|text| Skill::parse(id, &text, *own, registry));
            match read {
                Ok(skill) => {
                    skills.retain(|other| other.id != skill.id);
                    skills.push(skill);
                }
                Err(problem) => problems.push(format!("{}: {problem}", path.display())),
            }
        }
    }
    // what the person pinned or took off the panel, whatever the skill's own file says
    for (folder, own) in folders {
        let pins = own.then(|| std::fs::read_to_string(folder.with_extension("toml")).ok()).flatten().and_then(|text| text.parse::<toml::Table>().ok());
        for (id, pinned) in pins.iter().filter_map(|pins| pins.get("pinned")?.as_table()).flatten() {
            if let (Some(skill), Some(pinned)) = (skills.iter_mut().find(|skill| skill.id == *id), pinned.as_bool()) {
                skill.pinned = pinned;
            }
        }
    }
    skills.sort_by(|one, other| one.id.cmp(&other.id));
    (skills, problems)
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::daemon::tests::{Folder, tools};

    fn registry(folder: &Folder) -> Registry {
        Registry::parse(&tools(&folder.0)).unwrap()
    }

    #[test]
    fn a_skill_is_its_steps_checked_against_the_tools() {
        let folder = Folder::new("skill-parse");
        let registry = registry(&folder);
        let skill = Skill::parse("hello", "name = \"Say hello\"\nsteps = [\"test.say hello there\", \"test.put value=dark\"]\nphrase = \"Say  HELLO!\"", false, &registry).unwrap();
        assert_eq!(skill.steps[0].arguments["text"], "hello there");
        assert_eq!(skill.steps[1].arguments["value"], "dark");
        assert_eq!((skill.level, plain(&skill.phrases[0])), (Level::Reversible, "say hello".to_string()));
        // its level is the highest of its steps'
        let skill = Skill::parse("make", "name = \"Make\"\nsteps = [\"test.say a\", \"test.make 2\"]", false, &registry).unwrap();
        assert_eq!(skill.level, Level::WithSnapshot);
    }

    #[test]
    fn what_launches_a_skill_by_itself() {
        assert_eq!(trigger(" Login "), Ok("login".into()));
        assert_eq!(trigger("mode  Gamer"), Ok("mode gamer".into()));
        assert_eq!(trigger("8:05"), Ok("08:05".into()));
        for wrong in ["", "noon", "24:00", "8:5", "8:60", "mode", "mode a b", "mode ga/mer", "-1:00"] {
            assert!(trigger(wrong).is_err(), "{wrong}");
        }
        let folder = Folder::new("skill-when");
        let registry = registry(&folder);
        let skill = Skill::parse("hello", "name = \"Say hello\"\nsteps = [\"test.say hello\"]\nwhen = [\"login\", \"7:30\"]", true, &registry).unwrap();
        assert_eq!(skill.when, ["login", "07:30"]);
        assert!(Skill::parse("hello", "name = \"Say hello\"\nsteps = [\"test.say hello\"]\nwhen = \"sometimes\"", true, &registry).is_err());
    }

    #[test]
    fn the_packages_a_skill_needs() {
        let folder = Folder::new("skill-needs");
        let registry = registry(&folder);
        let written = |needs: &str| format!("name = \"Say hello\"\nsteps = [\"test.say hello\"]\nneeds = {needs}");
        let skill = Skill::parse("hello", &written("[\"obs-studio\", \"lib32-mesa\"]"), true, &registry).unwrap();
        assert_eq!(skill.needs, ["obs-studio", "lib32-mesa"]);
        for wrong in ["[\"--asdeps\"]", "[\"a b\"]", "[\"\"]", "[\"a;rm\"]"] {
            assert!(Skill::parse("hello", &written(wrong), true, &registry).is_err(), "{wrong}");
        }
        // with no tool that installs, it stays as it is written
        let same = skill.needing(&["obs-studio".to_string()], &registry);
        assert_eq!((same.steps.len(), same.level), (1, Level::Read));
        assert!(missing(&[]).is_empty());
    }

    #[test]
    fn a_skill_that_is_wrong_is_not_a_skill() {
        let folder = Folder::new("skill-wrong");
        let registry = registry(&folder);
        let wrong = |text: &str| Skill::parse("wrong", text, false, &registry).unwrap_err();
        assert!(wrong("name = \"x\"\nsteps = [\"test.none\"]").contains("no tool called"));
        assert!(wrong("name = \"x\"\nsteps = [\"test.put blue\"]").contains("test.put blue"));
        assert!(wrong("name = \"x\"\nsteps = [\"test.format\"]").contains("privileged"));
        assert!(wrong("name = \"x\"\nsteps = []").contains("steps"));
        assert!(wrong("name = \"x\"\nsteps = [\"test.say a\"]\nshell = \"id\"").contains("shell"));
        assert!(Skill::parse("../x", "name = \"x\"\nsteps = [\"test.say a\"]", false, &registry).is_err());
    }

    #[test]
    fn your_own_skill_stands_in_for_the_systems() {
        let folder = Folder::new("skill-load");
        let registry = registry(&folder);
        let (system, own) = (folder.0.join("system"), folder.0.join("own"));
        std::fs::create_dir_all(&system).unwrap();
        std::fs::create_dir_all(&own).unwrap();
        std::fs::write(system.join("hello.toml"), "name = \"Hello\"\nsteps = [\"test.say a\"]").unwrap();
        std::fs::write(system.join("other.toml"), "name = \"Other\"\nsteps = [\"test.say b\"]").unwrap();
        std::fs::write(own.join("hello.toml"), "name = \"My hello\"\nsteps = [\"test.say c\"]").unwrap();
        std::fs::write(own.join("broken.toml"), "name = \"Broken\"\nsteps = [\"test.none\"]").unwrap();
        let (skills, problems) = load(&[(system, false), (own, true), (folder.0.join("absent"), true)], &registry);
        let names: Vec<(&str, bool)> = skills.iter().map(|skill| (skill.name.as_str(), skill.own)).collect();
        assert_eq!(names, [("My hello", true), ("Other", false)]);
        assert!(problems.len() == 1 && problems[0].contains("broken.toml"));
        assert!(!skills[1].pinned);
        std::fs::write(folder.0.join("own.toml"), "[pinned]\nother = true\nnone = true").unwrap();
        let (skills, _) = load(&[(folder.0.join("system"), false), (folder.0.join("own"), true)], &registry);
        assert!(skills[1].pinned && !skills[0].pinned);
    }
}
