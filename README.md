<div align="center">

# saddlery

**A vendor-agnostic Unix toolkit convention for small, self-hosted AI agent tools, with self-rolling-back updates.**

[![Tests](https://github.com/emoubarak/saddlery/actions/workflows/ci.yml/badge.svg)](https://github.com/emoubarak/saddlery/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-3a9bff)](LICENSE)
![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-3a9bff)
![Zero Dependencies](https://img.shields.io/badge/dependencies-stdlib%20only-30d158)
![Agnostic](https://img.shields.io/badge/harness-vendor%20agnostic-7c5cff)

<p>
  <a href="#install">Quick Start</a> ·
  <a href="#use">Commands</a> ·
  <a href="#tools">Tool Catalog</a> ·
  <a href="docs/convention.md">Convention</a>
</p>

</div>

---

**Add small self-hosted tools for any coding agent one at a time, and automatically roll back if an update breaks a health check.**

- **Zero lock-in (harness or model):** every tool is a standalone repository using open `SKILL.md` specs and configurable `[engine]` endpoints (any CLI agent or OpenAI-compatible API).
- **One command interface:** `add`, `doctor`, `update`, `remove`, and `approvals` across every tool following the [convention](docs/convention.md).
- **Safe self-healing updates:** `saddlery update` merges incoming commits, runs `install` and `doctor`, and reverts automatically if any new check fails.

- `saddlery add <tool>`: clone its own repository, link its command and skill, run its own `install`.
- `saddlery update <tool>`: show the incoming commits, merge and run `install`, run its `doctor`, keep the new version if
  no new check fails, otherwise go back to the old one.

## Install

Linux, Python 3.11 or later (standard library only), git. From a clone of this repository:

```sh
./install.sh
saddlery list
saddlery add agent-sweep
saddlery doctor
```

## What it is

A convention for small self-hosted tools, and an optional installer for the ones that follow it. Each tool is its own
repository and installs without any of this.

## Use

| Command | What it does |
|---|---|
| `saddlery add <tool>` | clones it, links its command and skill, runs its `install` |
| `saddlery doctor` | runs the checks of every installed tool |
| `saddlery update [tool] [--preview]` | shows what arrives, merges, checks, goes back if a new check fails |
| `saddlery remove <tool>` | runs its `uninstall`, removes the links, keeps the clone and your config |
| `saddlery approvals` | one list of what the installed tools wait for you to decide |
| `saddlery identity` | name, language, and a private network address only if you ask for it |

## Configuration

`~/.config/saddlery/catalog.toml` adds tools; `SADDLERY_TOOLS_DIR` moves the clones.

## Tools

None needs another, or saddlery: each README says how to install the tool alone. Those that call a language model take the
one you name (`[engine]`: a command line agent or any OpenAI-compatible endpoint).

Tools that run, equip and watch coding and browser agents.

### Apps you run

They stay up, with a page to use them. Your agents can use them too.

| Tool | What it does |
|---|---|
| [browser-agents](https://github.com/emoubarak/browser-agents) | Run online tasks on persistent, logged-in browsers, with a human for logins, captchas and final clicks |
| [routines](https://github.com/emoubarak/routines) | Scheduled AI tasks on systemd user timers, with a web page to read the runs and approve drafts before anything is published |
| [local-inference](https://github.com/emoubarak/local-inference) | Arbitrate one GPU and the host RAM between local LLMs served by llama-swap and everything else |
| [content-board](https://github.com/emoubarak/content-board) | Plan, publish and follow what you post across projects and accounts, with comment replies you approve |

Also an app, installed from its own README: [agentdesk](https://github.com/emoubarak/agentdesk), GitHub issues, a calendar and coding agent terminals in one page.

### Add-ons for your agent

Skills, plugins and commands that you or your agent call when needed.

| Tool | What it does |
|---|---|
| [hindsight](https://github.com/emoubarak/hindsight) | Search what you told your agents, and turn repeated corrections into rules |
| [skill-router](https://github.com/emoubarak/skill-router) | Suggest every skill that fits a prompt, by rules in your own words |
| [model-router](https://github.com/emoubarak/model-router) | Send a task to the right model, by rules you write or a decision model you pick |
| [issue-triage](https://github.com/emoubarak/issue-triage) | Judges open GitHub issues against the current code, and can fix the simple ones with a coding agent |
| [account-state-check](https://github.com/emoubarak/account-state-check) | A browser agent reads your staging app as a chosen account state, and the database gives the verdict |
| [mobile-shot](https://github.com/emoubarak/mobile-shot) | Screenshot and probe a web page the way a phone sees it |
| [agent-sweep](https://github.com/emoubarak/agent-sweep) | Clear what coding agents and browser automation leave behind on a Linux machine |

## Contents

- `docs/convention.md`: the rules. `bin/convention-check <repo>` verifies them.
- `template/`: a working tool to start from. `helpers/`: small files to copy (model engine, notification, approvals).
- `bin/saddlery`: the installer.

## Tests

```sh
python3 -m unittest discover -s tests
```

## License

MIT
