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

### AI harness

Run, equip and watch coding and browser agents.

| Tool | What it does |
|---|---|
| [browser-agents](https://github.com/emoubarak/browser-agents) | Run online tasks on persistent, logged-in browsers, with a human for logins, captchas and final clicks |
| [voice-browser](https://github.com/emoubarak/voice-browser) | A Chromium side panel that carries out spoken or typed commands in your own signed-in browser |
| [routines](https://github.com/emoubarak/routines) | Scheduled AI tasks on systemd user timers, with a web page to read the runs and approve drafts before anything is published |
| [issue-triage](https://github.com/emoubarak/issue-triage) | Judges open GitHub issues against the current code, and can fix the simple ones with a coding agent |
| [hindsight](https://github.com/emoubarak/hindsight) | Search what you told your agents, and turn repeated corrections into rules |
| [claude-skill-router](https://github.com/emoubarak/claude-skill-router) | Suggest every skill that fits a prompt, by rules in your own words |
| [model-router](https://github.com/emoubarak/model-router) | Send a task to the right model by rules you write |
| [local-inference](https://github.com/emoubarak/local-inference) | Arbitrate one GPU and the host RAM between local LLMs served by llama-swap and everything else |
| [agent-sweep](https://github.com/emoubarak/agent-sweep) | Clear what coding agents and browser automation leave behind on a Linux machine |
| [account-state-check](https://github.com/emoubarak/account-state-check) | A browser agent reads your staging app as a chosen account state, and the database gives the verdict |
| [mobile-shot](https://github.com/emoubarak/mobile-shot) | Screenshot and probe a web page the way a phone sees it |

Also in this family, installed from its own README: [agentdesk](https://github.com/emoubarak/agentdesk), GitHub issues, a calendar and coding agent terminals in one page.

### Content, video and music

Record, make, publish and follow.

| Tool | What it does |
|---|---|
| [camera-studio](https://github.com/emoubarak/camera-studio) | Recording studio in the browser: cameras, microphones, loop station, phone camera in OBS |
| [prompter](https://github.com/emoubarak/prompter) | A full-screen teleprompter on your second monitor from a Markdown script |
| [satisfying-physics](https://github.com/emoubarak/satisfying-physics) | Vertical satisfying physics videos with a sound on every hit |
| [mashup](https://github.com/emoubarak/mashup) | The vocals of one song on the beat of another, mixed in a web page |
| [guitar-tuner](https://github.com/emoubarak/guitar-tuner) | A guitar tuner for the Linux desktop, with a browser version |
| [social-drafts](https://github.com/emoubarak/social-drafts) | Draft social posts per account with a model, and send only what a person approved |
| [content-board](https://github.com/emoubarak/content-board) | A self-hosted board that follows what a creator publishes, from one folder of plain files |

### Your machine, from anywhere

Self-hosted apps and remote access.

| Tool | What it does |
|---|---|
| [hubdeck](https://github.com/emoubarak/hubdeck) | One window with a side bar that holds your self-hosted and local web apps |
| [pocket-systemctl](https://github.com/emoubarak/pocket-systemctl) | A phone page to start, stop and restart systemd units and podman stacks and read their logs |
| [project-inventory](https://github.com/emoubarak/project-inventory) | One page per project: where it runs, its accounts, renewal dates and what needs fixing |
| [phone-remote](https://github.com/emoubarak/phone-remote) | Control your Android phones from a web browser |
| [sunshine-gnome-virtual-display](https://github.com/emoubarak/sunshine-gnome-virtual-display) | A virtual monitor matching the Moonlight client, for Sunshine on GNOME Wayland |
| [signal-bot](https://github.com/emoubarak/signal-bot) | A language-model bot for Signal groups, with an admin page, on any OpenAI-compatible engine |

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
