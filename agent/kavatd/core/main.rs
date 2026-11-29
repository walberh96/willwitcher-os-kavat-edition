//! kavatd: the daemon that runs the agent's tools.

use kavatd::daemon::Daemon;
use kavatd::log::Log;
use kavatd::registry::Registry;
use kavatd::serve;
use std::path::PathBuf;
use std::sync::Arc;

const USAGE: &str = "\
usage: kavatd [--tools <folder>] [--skills <folder>]   listen on $XDG_RUNTIME_DIR/kavatd.sock
       kavatd --check [--tools <folder>] [--skills <folder>]
                                           read the tools and the skills and list them, or
                                           say what is wrong

The tools are the .toml files of /usr/share/kavat/agent/tools, and the skills those of
/usr/share/kavat/agent/skills and of ~/.config/kavat/skills, which are yours. Every call is
written to ~/.local/state/kavat/agent/log.jsonl. kavat-ask is how the daemon is spoken to.";

const TOOLS: &str = "/usr/share/kavat/agent/tools";
const SKILLS: &str = "/usr/share/kavat/agent/skills";

fn run(arguments: &[&str]) -> Result<(), String> {
    let (mut check, mut folder, mut skills) = (false, TOOLS, SKILLS);
    let mut rest = arguments;
    loop {
        rest = match rest {
            [] => break,
            ["--check", rest @ ..] => {
                check = true;
                rest
            }
            ["--tools", given, rest @ ..] => {
                folder = given;
                rest
            }
            ["--skills", given, rest @ ..] => {
                skills = given;
                rest
            }
            ["--help" | "-h"] => {
                println!("{USAGE}");
                return Ok(());
            }
            _ => return Err(format!("that is not something kavatd takes\n\n{USAGE}")),
        };
    }
    let registry = Registry::load(&PathBuf::from(folder))?;
    // the system's skills, then the person's own, which stand in for them by name
    let mut skill_folders = vec![(PathBuf::from(skills), false)];
    let config = std::env::var("XDG_CONFIG_HOME").ok().filter(|folder| !folder.is_empty()).or(std::env::var("HOME").ok().map(|home| format!("{home}/.config")));
    if let (Some(config), false) = (config, check) {
        skill_folders.push((PathBuf::from(config).join("kavat/skills"), true));
    }
    if check {
        for tool in registry.tools() {
            println!("{:<18} {:<14} {}", tool.name, tool.level.word(), tool.description);
        }
        // a skill of the system's that is wrong is a mistake of the package's
        let (found, problems) = kavatd::skills::load(&skill_folders, &registry);
        for skill in &found {
            println!("{:<18} {:<14} {} ({} steps)", skill.id, skill.level.word(), skill.name, skill.steps.len());
        }
        if !problems.is_empty() {
            return Err(problems.join("\n"));
        }
        return Ok(());
    }
    let log = Log::at(Log::default_path()?);
    let log = match Log::of_the_session() {
        Some((mark, meanwhile)) => log.apart_while(mark, meanwhile),
        None => log,
    };
    log.ready()?;
    let path = serve::socket_path()?;
    let listener = serve::listen(&path)?;
    eprintln!("kavatd: {} tools, listening on {}", registry.tools().count(), path.display());
    // what the person chose for each level, kept by the settings
    let home = std::env::var("HOME").unwrap_or_default();
    let config = std::env::var("XDG_CONFIG_HOME").ok().filter(|folder| !folder.is_empty()).unwrap_or(format!("{home}/.config"));
    let permissions = std::path::Path::new(&config).join("kavat/permissions.json");
    serve::serve(listener, Arc::new(Daemon::new(registry, log).with_skills(skill_folders).with_permissions(permissions)));
    Ok(())
}

fn main() {
    let arguments: Vec<String> = std::env::args().skip(1).collect();
    let arguments: Vec<&str> = arguments.iter().map(String::as_str).collect();
    if let Err(problem) = run(&arguments) {
        eprintln!("kavatd: {problem}");
        std::process::exit(1);
    }
}
