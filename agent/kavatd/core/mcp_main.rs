//! kavatd-mcp: the daemon's tools as an MCP server on standard input and output.
//!
//! The agent's brain starts this and speaks MCP to it; each request is carried to kavatd
//! on its socket. When the daemon holds a call for a confirmation, the person is asked by
//! the program in `KAVATD_ASK_PERSON`, or by `/usr/lib/kavat/agent-confirm`: it is given
//! the tool, why it waits and the exact command, and its leaving with 0 is a yes. With no
//! such program, or one that fails, the answer is no. That program shows the question
//! where the person is: the panel, the terminal of `kavat ask`, or a notification.

use kavatd::{mcp, serve};
use serde_json::Value;
use std::io::{BufRead, Write};
use std::os::unix::net::UnixStream;
use std::process::{Command, Stdio};

const ASKS: &str = "/usr/lib/kavat/agent-confirm";

/// One request to the daemon, on a connection of its own.
fn carry(request: &Value) -> Result<Value, String> {
    let path = serve::socket_path()?;
    let mut stream = UnixStream::connect(&path).map_err(|error| format!("kavatd is not running ({}: {error})", path.display()))?;
    serve::ask(&mut stream, request)
}

/// The person, asked on the desktop. Anything but a clear yes is a no.
fn person(held: &Value) -> bool {
    let program = std::env::var("KAVATD_ASK_PERSON").unwrap_or_else(|_| ASKS.to_string());
    let command: Vec<&str> = held["command"].as_array().into_iter().flatten().filter_map(Value::as_str).collect();
    Command::new(program)
        .arg(held["tool"].as_str().unwrap_or(""))
        .arg(held["why"].as_str().unwrap_or(""))
        .args(command)
        .stdin(Stdio::null())
        .stdout(Stdio::null())
        .status()
        .map(|status| status.success())
        .unwrap_or(false)
}

fn main() {
    let stdin = std::io::stdin();
    let mut stdout = std::io::stdout();
    let mut bridge = mcp::Bridge::default();
    for line in stdin.lock().lines() {
        let Ok(line) = line else { break };
        if line.trim().is_empty() {
            continue;
        }
        let answer = match serde_json::from_str::<Value>(&line) {
            Ok(message) => bridge.answer(&message, &mut carry, &mut person),
            Err(_) => Some(serde_json::json!({ "jsonrpc": "2.0", "id": Value::Null, "error": { "code": -32700, "message": "that line is not JSON" } })),
        };
        if let Some(answer) = answer {
            if writeln!(stdout, "{answer}").and_then(|_| stdout.flush()).is_err() {
                break;
            }
        }
    }
}
