---
name: project-docs-wiki
description: >
  Turn a repo's engineering Markdown into a Docs-as-Code wiki (curated nav,
  search, one-click local preview, CI build), or run a docs governance round
  (inventory → confirm → archive/merge → fact-check → wiki ports → build →
  diff then commit). Use for wiki / 资料库 / 知识库 / VitePress / MkDocs,
  docs cleanup, 文档全面核查/整理, 双仓文档联动, GitHub Wiki alternatives,
  one-click wiki start, or organizing/merging/archiving docs/. Even if they
  only say 「把文档做成站点」 or 「工程资料怎么查」 or 「文档又乱了整理一下」,
  follow this skill instead of dumping files into GitHub Wiki or Notion as a
  second source of truth. Do not create a separate skill for governance —
  use Mode B below.
metadata:
  author: dayao (https://github.com/yaocoder)
---

# Project Docs Wiki

把仓库里已有的工程 Markdown 做成**可检索、可预览、跟 git 同版本**的资料库。站点只渲染，不另起一份正文。

本技能来自多次真实落地：先治理文档，再挂 VitePress，再给一键启动与 CI 门禁。跳过治理直接搭站，侧栏会变成垃圾场。

**不要**为「全面核查 / 整理 docs」另建平行技能；治理回合是本技能的 **模式 B**。

## When this applies

- 用户要 wiki / 资料库 / 知识库 / 文档站点
- 用户要整理 `docs/`：删冗余、归档过时、合并重复、修断链
- 用户要**全面核查、治理回合、双仓文档联动、跨仓契约互链**
- 用户要本地预览、一键启动、CI 构建文档站
- 用户提到 GitHub Wiki / Notion / Confluence 当工程文档主站（改成 Docs-as-Code）

## Defaults (do not reopen unless user insists)

| Decision | Default | Why |
|----------|---------|-----|
| Stack | **VitePress** on existing `docs/` | Vue/pnpm repos; Markdown stays in place |
| Source of truth | git Markdown | Dual copies drift |
| Hosting phase 1 | `docs:dev` / `docs:build` + CI; **no** public Pages, **no** prod `/wiki/` | Ship browseable wiki first |
| Nav | **Curated** sidebar by layer | Full auto-nav of every file is unusable |
| GitHub Wiki | Do not use as primary | Separate git, weak review, weak access split |
| Dead links | `ignoreDeadLinks: true` in phase 1 | History links to apps/binaries; still fix links **you** break |
| Inventory depth | Directory counts + hotspot files | Never default to one row per Markdown in 200+ trees |

If the repo is Python-only with no Node, MkDocs Material is acceptable. Do not invent a third stack.

If the repo has `docs/文档维护规范.md`（或等价维护页），**以它为最高约束**；与本技能冲突时先改规范再改文档，或在过程记录写明例外。

---

## Choose a mode

| 模式 | 何时用 | 从哪节开始 |
|------|--------|------------|
| **A · 搭站** | 尚无 VitePress / 维护规范 / start-wiki，或只要预览+CI | [Workflow A](#workflow-a--bootstrap-wiki) |
| **B · 治理回合** | 已有站点或大量 docs；要核查、归档、对齐事实、跨仓互链 | [Workflow B](#workflow-b--governance-round)（细节：[references/governance-round.md](references/governance-round.md)） |

用户说「整理 + 做成 wiki」且树很乱：先 **B 盘点（停等确认）**，再清理，再补 **A** 里缺的搭站件。

多仓工作区（调用方 + 被调用方等）：走 **B**，并读 governance-round 的「多仓联动」附录。行业术语、账号总表路径、联动 rule **读各仓文件**，不要写进通用技能硬编码。

---

## Workflow A — Bootstrap wiki

### A1. Inventory, do not start with config

Read `docs/` (or whatever the repo uses). Classify every tree into **three layers**:

1. **Canonical** — product, architecture, API, test, ops (people should find these)
2. **External** — commercial, marketing, partner/custom (fold in nav)
3. **Process** — Q&A, session logs, `_archive/`, generated specs (entry only, not every file)

Also note: package manager, existing start scripts and ports, CI file, whether `docs/` already has a site.

If `docs/` is chaos, **clean before VitePress**（可用模式 B 的盘点门闩）. A pretty site on duplicate/outdated pages trains people to distrust docs.

### A2. Cleanup (high confidence only)

Do these; skip heroic rewrites of valid history.

**Delete** only empty stubs, 3-line pointers to a canonical doc, and zero-value rename notes.

**Archive** (move to that folder's `_archive/` + README，或仓约定的 `docs/归档/`) thin placeholders and superseded runbooks. Prefer archive over hard-delete for numbered product docs.

**Merge** same-day / same-theme short session notes into one file; update indexes. Do not merge unrelated bugs just because they are short.

**Move** files that sit in the wrong time bucket (e.g. August notes still in a Q3 dump).

**Renumber** when two docs share the same sequence number.

**Fix links** after moves. Scan relative Markdown links; rewrite:
- files moved into monthly/quarter folders
- docs relocated
- `file://` absolute paths → repo-relative
- missing indexes → add `README.md` for directories the sidebar will open

Do **not** mass-delete process history or implementation archives just to look tidy.

Write a short process note in the repo's session-log convention (if none exists, `docs/` changelog or `YYYY-MM-DD-docs-wiki.md`).

### A3. Maintenance rule (so the wiki does not rot)

Add a **document maintenance** page and link it from the docs index. It must say:

- One source of truth: git Markdown; the site only renders
- Where new files go (by layer / directory)
- Update in place vs archive when a design is replaced
- New canonical page → update directory README **and** VitePress sidebar if it should appear in nav
- No secrets, tokens, or customer host passwords in docs the site will build
- Checklist at the end of the file

Do not copy a retail-specific folder tree into an unrelated repo. Infer directories from **this** repo, then write the table.

Template: [references/maintenance-guide.md](references/maintenance-guide.md)

### A4. VitePress on existing docs (no second content tree)

```
docs/
  .vitepress/config.mts
  index.md          # wiki home; keep docs/README.md for GitHub
  ...unchanged Markdown
```

- `rewrites`: `:folder/README.md` → `:folder/index.md` (and one nested level). **Do not** rewrite root `README.md` to `index.md` if both exist — they fight.
- Root `index.md` = wiki landing (layers + how to preview).
- `base: '/'` in phase 1.
- `ignoreDeadLinks: true` in phase 1 after you have added missing directory READMEs. Historical docs always link to `apps/`, `CHANGELOG`, binaries, `reference/` gitignored trees. Failing CI on those blocks the wiki for no product value. Still fix links you **created** or **broke** in this change.
- `search.provider: 'local'`.
- Sidebar groups: 入门 → 正式(精选) → 对外(collapsed) → 过程(Q&A + session-log **entry only**).
- `_archive/` and bulk session logs stay off the main sidebar.

Copy and adapt: [references/vitepress-config.md](references/vitepress-config.md)

### A5. Package scripts and gitignore

Root `package.json` (or the docs package if the repo already isolates it):

```json
"docs:dev": "vitepress dev docs",
"docs:build": "vitepress build docs",
"docs:preview": "vitepress preview docs"
```

devDependency: `vitepress` (current 1.x).

gitignore:

```
docs/.vitepress/dist/
docs/.vitepress/cache/
```

Install with the repo's package manager (`pnpm add -Dw vitepress` when the repo is pnpm).

### A6. One-click start script

Do not tell people to run `pnpm docs:dev` as the only entry. VitePress default port **5173** collides with typical Vite/uni-app apps.

Add `./start-wiki.sh` at repo root（或仓约定的 `scripts/start-wiki.sh`）:

- Default port **5177** (or the first free port above the app range); `WIKI_PORT` / `WIKI_HOST`
- Multi-repo workspace: **stagger ports** (e.g. 5177 / 5178); document both
- `--fg` / `--stop` / `--status`; background by default
- PID + log under `.local-run/` (or the repo's existing local-run dir)
- **Never** use `vitepress --version` as a health check — some versions start `dev`
- Detect vitepress via `node_modules/vitepress/package.json`; install if missing
- macOS `open` the URL unless `NO_OPEN=1`

Copy from [scripts/start-wiki.sh](scripts/start-wiki.sh) and replace package-manager invocations if the repo is npm/yarn.

Wire the script into the ops/docs index so it is discoverable.

### A7. CI gate

Add a job that only does install + `docs:build` (or `npm run docs:build`). Fail the PR if the wiki does not build. Do not attach Pages deploy in phase 1.

Prefer the repo's existing CI policy（例如仅 `workflow_dispatch`）when adding jobs.

### A8. Verify

```bash
./start-wiki.sh          # HTTP 200 on the chosen port
./start-wiki.sh --stop
pnpm docs:build          # or npm/yarn equivalent
```

Sidebar must reach: maintenance guide, architecture or equivalent canonical area, ops, Q&A.

---

## Workflow B — Governance round

用于已有（或即将有）docs/wiki 的**全面核查与整理**。完整清单见 [references/governance-round.md](references/governance-round.md)。

### B0. Hard rules (summary)

- Code is truth; planning ≠ shipped; research GA ≠ production ready
- One canonical doc per topic; wiki renders only
- Archive before hard-delete; process bodies untouched (indexes only)
- No secrets/passwords in buildable docs; optional single `account_source` page
- Curated sidebar — **not** 1:1 with every file
- Fix links you break; do not require zero historical dead-link warnings

### B1. Inventory → **STOP for confirmation**

Per repo, deliver tables:

1. Top-level dirs: md counts + layer
2. Duplicate / overlapping themes
3. Hotspot file verdicts: 保留 / 更新 / 合并到 X / 归档 / 删除 + one-line reason
4. Fact mismatches vs code (path, claim, actual)
5. Nav orphans worth knowing (high-value only)

**Do not** default to one row per file in large trees. Expand only hotspots.

**Do not** start mass moves until the user confirms（或明确说「按此执行」）.

### B2. After confirmation — formal docs

Merge duplicates, update stale facts, fill missing directory READMEs.

Page headers (`用途 / 读者 / 最后更新 / 状态`): required on **new** canonical pages; backfill pages **touched this round**; skip process/archive bulk.

Cross-link contracts when `cross_links` or dual-repo workspace applies; keep shared field descriptions consistent (e.g. locale, scene).

Align root README / AGENTS.md / equivalent when they contradict docs.

### B3. Wiki tune-up

Refresh curated sidebar + homepage positioning; multi-repo → link peer wiki + stagger ports; run `docs:build`.

### B4. Close-out

- Change summary counts + lists per repo
- One process note per repo (session-log convention)
- Show **diffstat**; commit **only after user confirms**
- Commit message default: `docs(scope): 中文摘要`; one commit per repo

---

## What not to do

- GitHub Wiki or Notion as a **second** body of docs
- Auto-sidebar of every Markdown file including archives and daily logs
- Putting secrets into the static site
- Rewriting all historical Markdown structure just to please the generator
- Public GitHub Pages / production Nginx `/wiki/` unless the user explicitly asks for phase 2
- Starting `vitepress --version` in scripts
- Creating a **separate** skill that duplicates this governance round
- Inventorying every process-log file by default
- Demanding sidebar ↔ filesystem 1:1 mapping

---

## Phase 2 (only if asked)

GitHub Pages (`base` = repo name) or Nginx subpath (`base: '/wiki/'`). Still no dual editing on the host.

---

## Test prompts (for later eval)

1. 「把这个仓库的 docs 做成 wiki 资料库」
2. 「文档又乱了，整理后再能本地打开检索」
3. 「不要 GitHub Wiki，用现有 Markdown 做站点，还要一键启动」
4. 「两仓文档全面核查整理，先盘点等我确认再改」
5. 「按治理回合整理 docs，对齐代码事实和跨仓契约」
