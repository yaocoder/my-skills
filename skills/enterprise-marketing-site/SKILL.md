---
name: enterprise-marketing-site
description: >
  Bootstraps and optimizes B2B/enterprise marketing websites (Next.js or similar)
  using a reusable playbook: brand tokens + brand copy bag, IA lock, slim home,
  solutions pack (config specialty + feature blocks), capabilities vs products,
  capability deep-dives as #anchors (not new top nav), bilingual UI screenshots,
  asset pipeline, mobile shell, preview ops, critique loop, and fold-back into
  the skill. Use when the user asks to scaffold a company site, copy the website
  playbook, apply brand to a marketing site, build solutions/capabilities/products
  IA, harden an existing marketing site, sync EN/ZH product screenshots, add an
  Agent/capability feature module, create an enterprise-site skill/template, or
  says「官网模板」「建站 playbook」「企业官网技能」「拷 playbook」「填品牌做站」
  「优化官网技能」「回灌 playbook」.
metadata:
  author: dayao (https://github.com/yaocoder)
---

# Enterprise Marketing Site

Turn (or harden) a company marketing site with the **copy playbook → fill brand → run steps** workflow. Domain-agnostic. Site-specific SKUs, demo IPs, case numbers, and vertical slugs stay in the **target repo** `docs/OPTIMIZATION_LOG.md`, never in this skill.

## When you start

1. Read [references/playbook.md](references/playbook.md) (checklist source of truth).
2. Fill [references/brand-worksheet.md](references/brand-worksheet.md) with the user (or from Logo/`DESIGN.md`/`site.ts`). **Do not invent** hex, legal name, email, product EN name, or claims.
3. Confirm target repo path and stack (default assume Next.js App Router + Tailwind).
4. If target already has `docs/WEBSITE_REUSABLE_PLAYBOOK.md` / `OPTIMIZATION_LOG.md`, **diff against this skill’s playbook** — apply missing checkboxes; do not wipe site-private log entries.
5. Execute steps below in order unless the user scopes a subset (e.g.「只做 IA + 移动底栏」「只补英文截图」).

## Step 0 — Bootstrap (拷 playbook)

Into the **target project**:

| Artifact | Action |
|----------|--------|
| `docs/WEBSITE_REUSABLE_PLAYBOOK.md` | Copy from [references/playbook.md](references/playbook.md) |
| `docs/OPTIMIZATION_LOG.md` | Seed from [references/optimization-log-template.md](references/optimization-log-template.md) |
| `DESIGN.md` | If missing: seed [references/design-skeleton.md](references/design-skeleton.md) then apply brand; if exists: brand-apply only |
| `AGENTS.md` | Point agents to playbook + OPTIMIZATION_LOG + DESIGN + brand copy source (`site.ts` or equivalent) |
| `.cursor/rules/` | Install [references/cursor-rules/](references/cursor-rules/) (preview port + no auto remote deploy); replace `{{PREVIEW_PORT}}` |

Do **not** copy another product’s SKUs, demo hosts, or customer metrics.

## Step 1 — Brand apply (填品牌)

From the worksheet:

1. Set CSS tokens (`primary` / hover / focus / ink / surfaces) from Logo sample or stated hex.
2. Grep hard-coded old brand colors and glow rgba; replace.
3. Light header → transparent-bg logo; dark surfaces → white logo variant.
4. Favicon from mark crop, not full wordmark at 32px.
5. **Brand test:** remove nav logo mentally — first viewport must still signal this brand.
6. Footer secondary line = positioning / provider; slogan may live on Hero/CTA only.
7. Lock **brand copy bag** (`shortName` / `title` / `tagline` / `positioning` / `slogan` / `provider`) and **product EN name**; grep retired aliases.
8. Append dated notes to target `OPTIMIZATION_LOG.md`.

## Steps 2–9 — Playbook execution

Follow checkboxes in playbook sections **E–L**. Condensed agent actions:

| # | Name | Do |
|---|------|-----|
| 2 | IA lock | Fill page-duty table; desktop `nav` + mobile tab bar = **same** top-level set (4–5 tabs). |
| 3 | Home slim | Hero budget (brand + H1 + lede + ≤2 CTAs + one visual); pains once; closed-loop once; link out. No internal “TODO asset” copy on page. |
| 4 | Solutions pack | Problem chips → detail pages; five sections; config-driven specialty (`solutionLanding` / `feature`); no shared loop rail replay; screenshot blocks respect copy budget (1 lede + ≤3 bullets). |
| 5 | Capabilities vs Products | Capabilities = how it works; Products = catalog; **no** solution card grid clone on capabilities. New deep features → `#anchor` on Capabilities + home teaser, **not** a new top-level nav item by default. |
| 6 | Asset pipeline | 16:10 cards; zero text in generative art; shared form plates OK; `ASSET_PROMPTS.md`. Product UI shots: locale-suffixed files; PNG→webp into `public/`; no raw PPT dumps. |
| 7 | Mobile shell | Tab bar + safe-area; slim footer; sheet dialogs; `pb` for tab clearance. |
| 8 | Preview ops | Document port; rebuild after visible changes; refresh only agreed preview surface; **no** auto demo-host deploy. Purge cross-brand domain/env residue when hardening. |
| 9 | Critique loop | Run design critique (e.g. `/impeccable critique`); log P0/P1 into OPTIMIZATION_LOG; polish. |

Details and anti-patterns: [references/playbook.md](references/playbook.md).

## Step 10 — Baseline tag (optional)

When user asks to snapshot: annotated git tag `v0.0` / `v0.1` on a clean commit. Tag ≠ branch.

## Step 11 — Fold back into skill (optional)

When user asks to「优化技能 / 回灌 playbook」after a hardening round:

1. Extract **cross-site** lessons from target `OPTIMIZATION_LOG.md`.
2. Update this skill’s `references/playbook.md` (+ worksheet / SKILL body if needed).
3. Sync copies under `~/.cursor/skills/` and `~/.claude/skills/` if both exist.
4. Refresh target `docs/WEBSITE_REUSABLE_PLAYBOOK.md` from the skill playbook.
5. Leave SKUs, IPs, named metrics, and vertical slugs in the repo log only.

## Output contract

After a run, report briefly:

1. Brand tokens + copy-bag fields applied (hex / names).
2. IA table (page → job); note any `#anchor` capability modules.
3. Files created/updated (incl. locale screenshot pairs if bilingual).
4. Open P0/P1 from critique or self-check.
5. What remains user-owned (photography, legal copy, real case metrics).

## Anti-goals

- Skinning an unrelated vertical’s copy (“换皮”).
- Duplicating closed-loop / architecture / SKU essays across pages.
- Purple-on-white / cream+serif / Inter-default slop unless brand worksheet demands it.
- Inventing customer names, store counts, or accuracy %.
- Shipping demo IPs or console URLs into the skill files.
- Reusing Chinese UI screenshots on English pages (or vice versa) when locale assets exist or are required.
- Promoting a capability deep-dive into a sixth top-level nav without an explicit IA change.
- Leaving “待补 / placeholder prompt” strings on public pages.

## Examples

**New site:**「按 enterprise-marketing-site 从零搭 B2B 官网，品牌色 #0B3D91」→ Bootstrap → Brand → IA → Home…

**Harden existing:**「用官网 playbook 审 IA 和能力页重复」→ skip bootstrap copy if playbook present → Steps 2, 5, 9.

**Brand only:**「只填品牌到 DESIGN 和 CSS」→ Step 0 partial + Step 1.

**Bilingual shots:**「英文站补齐 App / 驾驶舱截图」→ Step 6 + playbook J；pair `*-en` assets；rebuild preview.

**Capability module:**「能力页加 Agent 专题」→ Step 5 `#anchor` + home teaser；claims advisory-only；no new top nav.

**Fold back:**「结合本站 OPTIMIZATION_LOG 优化 enterprise-marketing-site」→ Step 11.
