//! kavatd: the daemon between the agent and the system.
//!
//! The agent never gets a shell. It gets tools: each has a name, typed parameters, a
//! permission level and one exact command line, declared in a TOML file. A call is checked
//! against the tool, let through or held for a confirmation by its level, run with a
//! timeout and written to the log.
//!
//! This is the skeleton of phase 4: the registry, the gate, the log and the socket are
//! here, and the skills in `skills.rs`; the model and the search model are marked stubs
//! in `model.rs`, and are OpenJarvis' part, in `packages/kavat-agent/`.

pub mod daemon;
pub mod log;
pub mod mcp;
pub mod model;
pub mod registry;
pub mod run;
pub mod serve;
pub mod skills;
