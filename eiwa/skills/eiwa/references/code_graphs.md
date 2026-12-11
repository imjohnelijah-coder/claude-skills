# Code graphs (graphify): query the graph before reading files

Every one of the owner's repositories carries a graphify knowledge graph in `graphify-out/`
(`graph.json`, `graph.html`, `GRAPH_REPORT.md`), plus graphify's project setup in `.claude/` and a
graphify section in `AGENTS.md` / `CLAUDE.md`. The graph maps files, classes and functions and how
they call, import and depend on each other. A query returns a small, scoped answer, so Claude reads a
few lines instead of whole files. That is where the token saving comes from.

## The rule (standing, AUTO)

For a question about code in a repository that has `graphify-out/graph.json`:

1. Ask the graph first.
   - Where something is defined: `graphify def NAME`
   - Who calls it / what it calls: `graphify callers NAME`, `graphify callees NAME`
   - How two things connect: `graphify path "A" "B"`
   - One concept and its neighbours: `graphify explain "X"`
   - A broad "how does this feature work" question: `graphify query "<question>" --budget 2000`
2. Open raw files only at the lines the graph points to.
3. After changing code, refresh the graph with `graphify update .` (local, no LLM, no cost).
4. Put this rule in every subagent prompt that explores code.

Skip the graph when the repo is tiny (under about 100 nodes, as in prompt-only skill repos: reading
the one file is cheaper) or when the task is about the graph itself being wrong.

## Gates

| Action | Level | Why |
|---|---|---|
| `graphify query / def / callers / path / explain / update` | AUTO | Local, read-only or rebuild-only, free |
| Install graphify on a machine (`uv tool install graphifyy`) | CONFIRM | Changes the owner's environment |
| Semantic pass over docs, PDFs, images or video (`/graphify` with an API key, `graphify label`) | CONFIRM, and the Claude API Cost & Token Control Playbook applies | Calls a paid model per file |
| Hosting a graph as a remote MCP server or using the hosted Graphify service | SIGN-OFF | Puts code on a server that someone else can reach; may cost money |
| Committing a rebuilt `graph.json` over 100 MB | REFUSE | GitHub rejects it; keep it local (openmotion already does) |

## Where graphs can be used

- **Claude Code on the owner's machine**: automatic. The `.claude/` hooks steer Claude to the graph.
  Needs `uv tool install graphifyy` once.
- **Cloud sessions with a shell** (claude.ai sessions that can clone repos and run commands): Claude
  clones the repo, installs graphify in the session, and queries the committed graph. No rebuild
  needed unless the code changed.
- **Plain chats with no shell**: only through an MCP connector. `graphify-mcp --transport http
  --api-key ...` can serve one `graph.json` over Streamable HTTP, but a claude.ai connector needs a
  public HTTPS address, so this means hosting it (SIGN-OFF above).
- **Not a fit**: questions with no code repository behind them (writing, planning, business
  documents). The graph only knows what is in the repo.

## Keeping it current

- `graphify update .` after a pull or a code change; `graphify hook install` rebuilds on commit.
- A committed `graph.json` is rewritten whole on every build, so its diff in a pull request is large
  by design. Do not flag it as churn.
- Graph size and hubs for all repos are listed on the owner's "Repo knowledge graphs" hub page.
