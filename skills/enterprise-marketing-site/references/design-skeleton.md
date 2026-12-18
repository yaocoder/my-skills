---
version: alpha
name: "{{BRAND}}-marketing-visual-system"
description: "{{BRAND}} marketing site visual system. Replace tokens after Logo sampling. Light canvas default; one optional signature dark panel if brand requires it."
---

colors:
  primary: "{{PRIMARY}}"
  on-primary: "#ffffff"
  primary-hover: "{{PRIMARY_HOVER}}"
  primary-focus: "{{PRIMARY_FOCUS}}"
  ink: "{{INK}}"
  ink-muted: "{{INK_MUTED}}"
  ink-subtle: "{{INK_SUBTLE}}"
  canvas: "#ffffff"
  surface-1: "{{SURFACE_1}}"
  surface-2: "{{SURFACE_2}}"
  hairline: "{{HAIRLINE}}"
  hairline-strong: "{{HAIRLINE_STRONG}}"
  accent-restricted: "{{ACCENT}}"  # e.g. brand red — mini elements only

typography:
  # Prefer distinctive pair; avoid default Inter/Roboto/Arial stacks unless brand mandates.
  display: "{{LATIN_FONT}}, {{CJK_FONT}}"
  body: "{{LATIN_FONT}}, {{CJK_FONT}}"

rounded:
  md: 8px   # buttons — avoid pill unless brand requires
  lg: 12px  # cards

spacing:
  section: 96px

---

## Rules (edit with brand)

- Do not use primary as full-bleed section background unless DESIGN explicitly allows.
- One signature visual max on the home first viewport; document it here; if abandoned, update this file the same day.
- Restricted accent: badges / LIVE only — not large fills.
- Buttons: `rounded.md`, not capsule — unless worksheet says otherwise.
- Cards: hairline + light elevation; no multi-layer neon glow.
- Marketing imagery: no readable fake UI text in generative art.

## Signature visual

Describe or delete:

- Name:
- Where used:
- What replaces it when photography ships:
