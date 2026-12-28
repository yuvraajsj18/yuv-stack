# yuv-stack

The agent skills I use the most: a few of my own, and the ones from other people
that I rely on every week. They work in Claude Code, Codex and other agents that
read `SKILL.md` files.

Inspired by Theo's [tstack](https://github.com/t3dotgg/tstack).

## Install

```bash
npx skills add yuvraajsj18/yuv-stack                      # choose from a list
npx skills add yuvraajsj18/yuv-stack --skill review-loop  # just one
```

## My skills

| Skill | Say | What it does |
|---|---|---|
| [`review-loop`](skills/review-loop) | "review loop" | A second model reviews your change in a loop until both agree. Uses GPT-6.3 Astra at high reasoning, or any model you name: "review loop with Opus". Adapted from tstack's `sol-loop`. |
| [`status-check`](skills/status-check) | "where are we?" | One table with what is done, what is left and what needs your decision, checked live. |
| [`dont-write-like-ai`](skills/dont-write-like-ai) | "does this sound like AI?" | Finds AI-writing tells in a draft and fixes them. Includes a scanner script. Draws on Wikipedia's [Signs of AI writing](https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing). |
| [`create-architecture-diagram`](skills/create-architecture-diagram) | "turn this into an architecture diagram" | Turns a sketch or a description into an editable HTML diagram, with matching dark and light PNGs. |

## Skills by other people that I use heavily

**I did not write these.** They are copied here, with their licences, so you can
install my whole setup at once. They are unchanged unless marked **Adapted**. Go
to the original for the latest version, and give the author a star.

| Skill | By | What I use it for |
|---|---|---|
| [`full-stop`](skills/full-stop) | [Theo Browne, tstack](https://github.com/t3dotgg/tstack) | Takes a change to a PR that is ready for me to merge. **Adapted**, see below. |
| [`full-send`](skills/full-send) | [Theo Browne, tstack](https://github.com/t3dotgg/tstack) | Same, but merges it too. **Adapted**, see below. |
| [`file-pr`](skills/file-pr) | [Theo Browne, tstack](https://github.com/t3dotgg/tstack) | Short PRs that lead with the problem. |
| [`babysit-pr`](skills/babysit-pr) | [Theo Browne, tstack](https://github.com/t3dotgg/tstack) | Watches a PR through CI and review. `full-stop` and `full-send` need it. |
| [`leaving-pr-comments`](skills/leaving-pr-comments) | [Theo Browne, tstack](https://github.com/t3dotgg/tstack) | Formats comments an agent posts for me. |
| [`shadcn`](skills/shadcn) | [shadcn/ui](https://github.com/shadcn-ui/ui) | Adds, fixes and styles shadcn components. |
| [`emil-design-eng`](skills/emil-design-eng) | [Emil Kowalski](https://github.com/emilkowalski/skills) | UI polish and animation decisions. |

### What I changed in `full-stop` and `full-send`

An agent that works alone makes many small choices you never hear about. My
versions make it show them:

- **It lists every choice and assumption** you did not specify, at the end of the
  report.
  - **One-way doors** are hard to reverse, so they come first: what it chose, why,
    what else it considered, and what undoing it would take.
  - **Two-way doors** are easy to change, so they get one line each.
- **It asks before a one-way door** you have not approved, such as deleting data or
  running a migration.

`full-send` still merges without asking, and `full-stop` still never merges.

Also in heavy use, but best installed from the source:

- [Stageshow](https://github.com/benjitaylor/skills) by Benji Taylor makes faux
  product UI that looks real: `npx skills add benjitaylor/skills --skill stageshow`
- [Aside](https://aside.com) lets agents use my own signed-in browser. Its CLI
  comes with its own skill.

Exact versions and licences are in [THIRD_PARTY.md](THIRD_PARTY.md).

## Requirements

- The PR skills need the [GitHub CLI](https://cli.github.com), signed in.
- `create-architecture-diagram` needs Node.js and Playwright to render the PNGs.
- `review-loop` needs a tool that can start a subagent on another model.
  [T3 Code](https://github.com/pingdotgg/t3code) can do this across providers.

## License

My skills are [MIT](LICENSE). Each copied skill keeps its own licence in its folder.
