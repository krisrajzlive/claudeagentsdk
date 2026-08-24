# Graph Report - webapp  (2026-08-24)

## Corpus Check
- 11 files · ~3,143 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 62 nodes · 57 edges · 12 communities (11 shown, 1 thin omitted)
- Extraction: 100% EXTRACTED · 0% INFERRED · 0% AMBIGUOUS
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `f85acde8`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- devDependencies
- .oxlintrc.json
- App
- main.py
- package.json
- Claude Agent SDK Chat App
- scripts
- agent-chat-backend
- React + Vite

## God Nodes (most connected - your core abstractions)
1. `scripts` - 5 edges
2. `App()` - 5 edges
3. `Claude Agent SDK Chat App` - 5 edges
4. `plugins` - 3 edges
5. `react` - 3 edges
6. `rules` - 3 edges
7. `React + Vite` - 3 edges
8. `health()` - 2 edges
9. `root()` - 2 edges
10. `chat()` - 2 edges

## Surprising Connections (you probably didn't know these)
- `plugins` --extends--> `react`  [EXTRACTED]
  frontend/.oxlintrc.json → frontend/.oxlintrc.json  _Bridges community 1 → community 2_

## Import Cycles
- None detected.

## Communities (12 total, 1 thin omitted)

### Community 0 - "devDependencies"
Cohesion: 0.18
Nodes (11): devDependencies, oxlint, @types/react, @types/react-dom, vite, @vitejs/plugin-react, oxlint, @types/react (+3 more)

### Community 1 - ".oxlintrc.json"
Cohesion: 0.25
Nodes (7): plugins, rules, react/only-export-components, react/rules-of-hooks, $schema, oxc, warn

### Community 2 - "App"
Cohesion: 0.43
Nodes (4): App(), handleKeyDown(), sendPrompt(), react

### Community 3 - "main.py"
Cohesion: 0.33
Nodes (6): chat(), health(), FastAPI backend for the Claude Agent SDK chat demo. Each WebSocket connection…, root(), get, websocket

### Community 4 - "package.json"
Cohesion: 0.20
Nodes (9): dependencies, react, react-dom, name, private, type, version, react (+1 more)

### Community 5 - "Claude Agent SDK Chat App"
Cohesion: 0.33
Nodes (5): Claude Agent SDK Chat App, Knowledge graph, Run locally without Docker, Run with Docker, Windows note

### Community 6 - "scripts"
Cohesion: 0.40
Nodes (5): scripts, build, dev, lint, preview

### Community 10 - "React + Vite"
Cohesion: 0.50
Nodes (3): Expanding the Oxlint configuration, React Compiler, React + Vite

## Knowledge Gaps
- **26 isolated node(s):** `agent-chat-backend`, `$schema`, `oxc`, `react/rules-of-hooks`, `warn` (+21 more)
  These have ≤1 connection - possible missing edges or undocumented components.
- **1 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `devDependencies` connect `devDependencies` to `package.json`?**
  _High betweenness centrality (0.104) - this node is a cross-community bridge._
- **Why does `scripts` connect `scripts` to `package.json`?**
  _High betweenness centrality (0.049) - this node is a cross-community bridge._
- **What connects `agent-chat-backend`, `$schema`, `oxc` to the rest of the system?**
  _26 weakly-connected nodes found - possible documentation gaps or missing edges._