# Phase 2 — Apple Liquid Glass Redesign Blueprint (Ready for Implementation)

> **Status:** Blueprint only — **not yet implemented** (no upstream files modified).

## 1. Guiding Design Principle
Implement Apple Liquid Glass as a **non-destructive, additive CSS + template-token layer** inside `horilla_theme` that:
- Works seamlessly across **all 13 Horilla color themes** and **Light / Dark modes**.
- Preserves **100% of Django views, URLs, HTMX swaps, Alpine.js directives, Select2, Chart.js, ApexCharts, and RBAC logic**.
- Keeps `prefers-reduced-transparency` and keyboard focus accessibility first-class.

## 2. Single-Layer Implementation Strategy
Create **one** master stylesheet:
`horilla_theme/static/horilla_theme/assets/css/liquid_glass.css`
and load it **last** in `horilla_theme/templates/index.html` (after `tailwind.css`, `dark.css`, `global.css`, `v1_styles.css`).

## 3. Core Design Tokens
```css
:root {
  --lg-canvas-light: radial-gradient(1200px circle at 10% 0%, rgba(255, 114, 94, 0.08), transparent 55%),
                     radial-gradient(900px circle at 90% 100%, rgba(99, 102, 241, 0.08), transparent 55%),
                     #f4f5f8;
  --lg-surface: rgba(255, 255, 255, 0.68);
  --lg-surface-elevated: rgba(255, 255, 255, 0.82);
  --lg-surface-sidebar: rgba(255, 255, 255, 0.62);
  --lg-border: rgba(255, 255, 255, 0.72);
  --lg-border-subtle: rgba(15, 23, 42, 0.07);
  --lg-blur: blur(22px) saturate(180%);
  --lg-shadow: 0 8px 32px rgba(15, 23, 42, 0.07), inset 0 1px 0 rgba(255, 255, 255, 0.85);
  --lg-radius-card: 20px;
  --lg-radius-control: 12px;
  --lg-radius-pill: 9999px;
  --lg-transition: 180ms cubic-bezier(0.22, 1, 0.36, 1);
}

html.dark {
  --lg-surface: rgba(24, 26, 36, 0.62);
  --lg-surface-elevated: rgba(32, 35, 48, 0.78);
  --lg-surface-sidebar: rgba(18, 20, 28, 0.68);
  --lg-border: rgba(255, 255, 255, 0.12);
  --lg-border-subtle: rgba(255, 255, 255, 0.08);
  --lg-shadow: 0 10px 36px rgba(0, 0, 0, 0.35), inset 0 1px 0 rgba(255, 255, 255, 0.10);
}
```

## 4. Highest-Leverage Target Components (Ordered Rollout)
| Phase | Component / File | Redesign Upgrade |
| --- | --- | --- |
| **Wave 1 (Shell)** | `index.html`, `components/header.html`, `components/sidebar.html` | Ambient mesh canvas, floating translucent glass sidebar rail, frosted sticky header bar, crisp active pill indicator |
| **Wave 2 (Dashboard)** | `components/dashboard.html`, `components/dashboard_tiles.html` | Glass KPI tiles with specular top edge, `tabular-nums`, balanced spacing, clean Chart.js/ApexCharts cards |
| **Wave 3 (Tables & Filters)** | `generic/horilla_list_table.html`, `horilla_nav.html`, `modern_filter_panel.html`, `horilla_card.html` | Translucent floating filter drawer, hairline row dividers, sticky frosted table header, pill badges, smooth hover state |
| **Wave 4 (Profiles & Forms)** | `generic/horilla_profile_view.html`, `horilla_tabs.html`, `form.html`, `delete_confirmation.html` | Segmented glass tab bar, frosted modals with backdrop blur, elevated inputs with crisp theme focus rings |
| **Wave 5 (Auth & Polish)** | `login.html`, `forgot_password.html`, `reset_password.html` | Centered floating glass auth card over subtle ambient gradient + `prefers-reduced-transparency` accessibility fallback |

## 5. Accessibility & Performance Guardrails
- Always add `@media (prefers-reduced-transparency: reduce)` solid-surface fallback.
- Ensure minimum `4.5:1` text contrast on translucent cards in both light & dark modes.
- Keep `:focus-within` support on `.dropdown-wrapper` menus so keyboard navigation works without hover.
- Avoid applying `backdrop-filter` to every individual `<tr>` row — apply it only to shell/card/modal/sticky-header containers for smooth 60 fps scrolling.
