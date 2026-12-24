# Contract: a drafts hub

A tool that writes texts (the writer) can hand them to any program that lets a person approve them (the hub).
Optional on both sides: the writer works alone without a hub. Implemented by routines (hub) and social-drafts (writer).

## Command

The writer's config names the hub as an argv list (`hub_command`). Every verb prints JSON on stdout, exits 0 on
success, 1 when refused (reason on stderr), 2 on wrong usage.

| Verb | Output |
|---|---|
| `drafts list [--task TASK] [--state approved\|open\|all] --json` | list of drafts, newest first. `approved`: approved, not published. `open`: waiting for review or approved, not published. `all` (default): every draft |
| `drafts publish TASK RUN ID [--url URL]` | marks an approved draft as published |
| `drafts reject TASK RUN ID` | rejects a draft |
| `tasks paused --json` | list of task ids the owner has paused |

A draft:

```json
{"task": "weekly-posts", "run": "20300107-070000", "id": "1", "ref": "account/2030-01-07/text",
 "status": "pending|approved|rejected|published", "title": "", "context": "", "text": "", "proposed_text": "",
 "kind": "post", "platform": "", "link": "", "changed_at": null}
```

`text` is what the person approved, `proposed_text` what the writer deposited. `run` and `id` identify the draft.
`changed_at` is ISO 8601 with offset, or null. `drafts publish` and `drafts reject` print the draft in the shape above.
Task ids have at least 2 characters.

## Deposit

When the hub runs the writer, it sets `DRAFTS_DIR` to the folder of that run. The writer puts there:

- `drafts.json`: a list of `{"title", "context", "text", "platform", "link", "ref", "kind", "media": [names],
  "max_chars", "thread"}`; only `text` is required. Media files go in `DRAFTS_DIR/media/`.
- `result.md`: a short summary of the run.

The hub ignores any status or id written in that file: a writer can never approve its own draft.
Without `DRAFTS_DIR`, nothing is deposited.
