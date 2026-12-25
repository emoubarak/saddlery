# Convention for standalone tools

A shared way of building tools, not shared code. Each tool is its own repository, installs and works alone, and never
imports a package common to the others. `bin/convention-check` verifies what can be verified; the rest is reviewed.

## 1. Standalone first

- One repository per tool. `git clone` and the tool's own `install` verb are enough; the saddlery installer is a
  convenience, never a requirement.
- No shared runtime library. A small helper (see `helpers/`) may be copied into a tool, with a line saying where from;
  the copy then belongs to the tool.
- No tool requires another. Integration is optional, through the contracts of section 8, and each one is listed in the
  README under "Works with", as "works with X if present", with what happens without it.

## 2. Repository layout

```
tool.toml              manifest (section 3)
<name>                 the command (one executable file, or the launcher of a package or container stack)
README.md              section 10
LICENSE
skills/<name>/SKILL.md Agent Skills format (section 9)
tests/
.github/workflows/     calls the reusable workflow, or runs ruff, the tests and convention-check
```

## 3. Manifest: `tool.toml`

```toml
name = "my-tool"                 # also the command, config folder and unit prefix
summary = "One sentence."
command = "my-tool"              # path of the executable inside the repository
skill = "skills/my-tool"         # optional
approvals = false                # true when the tool has the approval verbs of section 8
engine = false                   # true when the tool calls a language model
```

It is data for the installer and the checker. The tool itself does not need it to run.

## 4. Command line

Every tool is fully usable from a plain shell, and `--help` is enough for a person or any agent to drive it.

| Verb | Contract |
|---|---|
| `install [--enable]` | writes the config only if absent, writes systemd user units, enables them only with `--enable` |
| `uninstall [--purge]` | disables and removes its units; keeps the config and secrets unless `--purge` |
| `doctor [--json]` | exit 1 only on a failure; a check that crashes is a failure |
| `config [--path]` | the effective configuration; secret names only, never values |
| `status [--json]` | config file and units |
| `serve` | only for a tool with a server |

`doctor --json` prints `[{"status": "ok"|"warning"|"failure", "name": "...", "detail": "..."}]`.
`status --json` prints `{"tool": "...", "config": "...", "units": [{"unit", "enabled", "active"}]}`.
Exit status: 0 success, 1 failure, 2 wrong usage or unreadable configuration. There is no `update` verb: a clone is
updated with `git pull`; the installer adds checks and a rollback around it.

## 5. Configuration and secrets

- `~/.config/<name>/config.toml`. Two variables move it (dashes become underscores): `<NAME>_HOME` is a folder that
  holds `config.toml`, `secrets.env` and whatever else belongs to the instance; `<NAME>_CONFIG` names one config file
  and wins over `<NAME>_HOME`.
- An owner's private instance is that folder. It can sit in the clone as `instance/`, listed in the tool's `.gitignore`,
  and be versioned on its own. Units written by `install` keep the variables.
- Secrets live apart, in `~/.config/<name>/secrets.env` (mode 600) or in the environment. Never in a versioned config.
- A file the owner wrote is never overwritten.

## 6. Network and services

- Listen on `127.0.0.1` by default. Announce another address (a private network) only when the owner chose it in the
  tool's config; never detect and record it silently.
- systemd **user** units. `install` overwrites only a unit it wrote itself and that was not edited since. Without a
  user systemd, the tool still works and `install` says that nothing was scheduled.
- Logs go to stderr (the journal under systemd).

Tests never reach the live user manager: a temporary `HOME` does not isolate `systemctl --user`, so every test that
runs `install`, `uninstall` or `status` puts a fake `systemctl` first on `PATH`.

## 7. Models: a pluggable engine, no default

A tool that calls a language model reads an `[engine]` table and refuses to guess when it is absent.

```toml
[engine]                          # a command line agent
type = "command"
command = ["claude", "-p"]        # the prompt goes to stdin, unless an argument is "{prompt}"

[engine]                          # or any OpenAI-compatible endpoint: local server, router or vendor
type = "openai"
base_url = "http://127.0.0.1:8080/v1"
model = "my-model"
api_key_env = "MY_API_KEY"        # optional; the name of the variable, never the key
```

Command examples, read from each program's `--help` on 2026-12-24 and not run against a model:
`["claude", "-p"]`, `["codex", "exec", "-"]`, `["opencode", "run", "{prompt}"]`, `["pi", "-p", "{prompt}"]`.
With `{prompt}` the text is visible in the process list: prefer stdin for anything private.

`helpers/engine.py` implements both kinds in the standard library. Harness-specific features (hooks, plugins, model
routing inside one product) are adapters in their own folder; the tool's core works without them.

## 8. Contracts between tools (all optional)

A tool exposes CLI verbs with `--json`, a local HTTP API it documents, or files in a format it documents. It never
reads another tool's private state.

- **Notification**: config key `notify_command` (an argv list). When set, the tool runs it with
  `{"tool", "title", "body", "url", "level"}` as JSON on stdin. Absent means no notification. Test tasks never notify.
- **Human approval**: the tool keeps its own pending actions and exposes `approvals list --json` and
  `approvals decide <id> approve|reject`. An item is
  `{"id", "title", "body", "status": "pending"|"approved"|"rejected"|"expired", "created", "expires"}` (ISO 8601 or
  null). Deciding an item that is not pending exits 1. The owning tool carries out what was approved. One inbox for
  several tools is then just a program calling these verbs (`saddlery approvals`). See `helpers/approvals.py`.
- **Drafts to approve before publishing**: [contracts/drafts-hub.md](contracts/drafts-hub.md).
- **Browser work**: a tool that needs a logged-in browser states it, and hands over to browser-agents if present.

## 9. Skills

`skills/<name>/SKILL.md` follows the [Agent Skills specification](https://agentskills.io/specification) (read
2026-12-24): `name` (lowercase, digits, single hyphens, at most 64, equal to the folder name) and `description` (at
most 1024). The skill tells an agent which verbs to use when, and relies on nothing but the command line.
The installer links it into `~/.agents/skills` by default; `--skills-dir` adds the folder a given harness reads.

## 10. README plan

1. One sentence: what it does and for whom. 2. Install. 3. Use. 4. Configuration. 5. **Scope**: what it owns and what it does
not do. 6. **Data sources**: each one, official API or browser or phone or local files, and why a
browser is used when it is. 7. **Works with**. 8. Tests. 9. Limits. 10. License.

## 11. Language, data and pages

- English identifiers, interface and documentation. Stored values may stay as they are and be mapped at display time.
- Official API first. Browser automation only when no API covers the need, with the reason written in the README.
- A tool with a web page may copy `assets/base.css`: light and dark, readable on a phone.

## 12. Continuous integration

`.github/workflows/tool-ci.yml` is a reusable workflow: ruff (give the command file in `lint_paths` when it has no
`.py` extension), tests on Python 3.11 to 3.13, convention-check. It is usable once published; until then a tool runs
ruff and the tests in its own workflow, and convention-check is run by hand from a clone of this repository.
Non-Python tools keep their own test job and run only convention-check.
