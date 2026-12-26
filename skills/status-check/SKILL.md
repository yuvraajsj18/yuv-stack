---
name: status-check
description: Trigger this if the user asks for a status, a status table, a run down, "where are we", or "what's left".
---

# Status Check

Give one table the user can read in 30 seconds and decide from.
Read-only: change, post, or merge nothing.

## 1. Check live state

Don't answer from memory. Check this thread's open and recently merged
PRs and issues, child threads and their latest results, CI and review
state, and the next release. If the user names a scope (a release, a
project), keep to it.

## 2. One table

| Item | What it does for users | Done | Left | Next |

- **Item:** linked number and a short plain name.
- **What it does for users:** the problem it solves, as a user sees it.
  No code names. Someone new to the work must understand it.
- **Done:** what is built, tested, reviewed, merged.
- **Left:** the real blockers, and who or what each one waits on.
- **Next:** one concrete step and who does it ("I push", "Sam
  approves", "Your yes").

Order rows: ready to merge, in progress, waiting on someone, on hold.
Put the release as its own row. Keep each cell short. Never split it
into several tables or add a second view.

## 3. Then stop

Under the table, at most 3 lines: the decisions you need from the user,
with your recommendation first. If something can go in the next
release, say so there.
