# saddlery

A convention for small self-hosted tools, and an optional installer for the ones that follow it. Each tool is its own
repository and installs without any of this.

## Install

Linux, Python 3.11 or later, git. From a clone of this repository:

```sh
./install.sh
saddlery list
saddlery add agent-sweep
saddlery doctor
```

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

They stay up, with a page or an extension. Your agents can use them too.

| Tool | What it does |
|---|---|
| [browser-agents](https://github.com/emoubarak/browser-agents) | Run online tasks on persistent, logged-in browsers, with a human for logins, captchas and final clicks |
| [routines](https://github.com/emoubarak/routines) | Scheduled AI tasks on systemd user timers, with a web page to read the runs and approve drafts before anything is published |
| [local-inference](https://github.com/emoubarak/local-inference) | Arbitrate one GPU and the host RAM between local LLMs served by llama-swap and everything else |
| [voice-browser](https://github.com/emoubarak/voice-browser) | A Chromium side panel that carries out spoken or typed commands in your own signed-in browser |

Also an app, installed from its own README: [agentdesk](https://github.com/emoubarak/agentdesk), GitHub issues, a calendar and coding agent terminals in one page.

### Add-ons for your agent

Skills, plugins and commands that you or your agent call when needed.

| Tool | What it does |
|---|---|
| [hindsight](https://github.com/emoubarak/hindsight) | Search what you told your agents, and turn repeated corrections into rules |
| [claude-skill-router](https://github.com/emoubarak/claude-skill-router) | Suggest every skill that fits a prompt, by rules in your own words |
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
