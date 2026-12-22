# Phase 2 — Visual & UI/UX Audit (Horilla HR `2.0`)

## Scope & Screenshot Status
- **Environment:** `http://localhost:8001` (Fedora 45 WSL2, 102 employees, 2,881 attendance rows)
- **Screenshot Directory:** `docs/phase-2-screenshots/{desktop,tablet,mobile,roles}/` (created)
- **Visual Inspection Method Honesty:**
  - Unauthenticated surfaces (`/initialize-database/`, `/login/` at `1440×900` and `390×844`) were **visually inspected** via browser automation with `0` console errors and `0` horizontal overflow on `/login/`.
  - Authenticated screens (`dashboard`, `employee`, `attendance`, `leave`, `payroll`, `recruitment`, `onboarding`, `offboarding`, `assets`, `helpdesk`, `pms`, `projects`, `documents`, `reports`, `settings`) were inspected via **template/CSS source analysis and authenticated HTTP + asset verification** (`92/92` unique `/static/` assets OK, `0` broken, `149–391 ms`). Authenticated Chromium screenshots at `1440×900`, `768×1024`, and `390×844` were **not** captured automatically because Playwright/Chromium is not installed in Fedora WSL and credentials are kept out of browser automation prompts.

## Current Visual System Assessment
| Dimension | Current State | Assessment / Opportunity |
| --- | --- | --- |
| Layout Shell | `horilla_theme/templates/index.html` with fixed sidebar (`sidebar.html`, 63 KB) + top header (`header.html`) | Solid centralized shell; ideal single leverage point for Liquid Glass |
| CSS Architecture | Coexisting **Tailwind static snapshot** + **deferred runtime `tailwindcdn.js` JIT** + **legacy `bootstrap.min.css`** + **`style.min.css`** + **`v1_styles.css` shim** + `dark.css` | **High complexity:** specificity collisions & duplicate box/button styles; needs a clean CSS variable token layer loaded last |
| Typography | Inter (`inter-font-style.css`) and Plus Jakarta Sans bundled locally | Good foundation; standardize scale (`--lg-text-*`) and numeric `tabular-nums` for payroll/KPI tables |
| Translucent Depth | `.sidebarModal` already uses `backdrop-filter: blur(2px)` + `rgba(255,255,255,0.96)` | Easy upgrade to true layered glass (`blur(24px) saturate(180%)`, subtle specular inset border, soft ambient canvas gradient) |
| Data Tables & Cards | Shared `generic/horilla_list_table.html` (33 KB), `horilla_card.html` (27 KB), `modern_filter_panel.html` (22 KB) | Dense bordered grids; benefit from generous row height, soft row dividers, floating glass sticky header, and pill status badges |
| Charts & Analytics | Chart.js + ApexCharts | Functional with 100+ employee demo data; harmonize palette to the active theme variable and avoid harsh gridlines |
| Dark Mode | Supported via `<html class="dark">` + `dark.css?v=53` | Must verify glass contrast and hairline highlights in both light and dark modes |

## Severity-Ranked UI/UX Defects
| ID | Severity | Area | Description | Recommendation |
| --- | --- | --- | --- | --- |
| `UI-DEF-001` | Medium | Asset Architecture | Dual CSS frameworks (`bootstrap.min.css` + `tailwind.css` + runtime `tailwindcdn.js` JIT) inflate payload & cause specificity conflicts | Scope new Liquid Glass overrides cleanly in `liquid_glass.css` via CSS custom properties and Horilla component selectors |
| `UI-DEF-002` | Low | Init Wizard Console | `ReferenceError: Accordion is not defined` (`web.frontend.min.js:28008`) & `gettext is not defined` (`index.js:4`) on `/initialize-database/` | Track upstream in `horilla/horilla-hr` `2.0` |
| `UI-DEF-003` | Low | Accessibility | Heavy use of icon-only buttons & hover-only `.dropdown-wrapper:hover .dropdown-content` menus in `global.css` | Add `:focus-within` support, visible focus rings, `aria-label` attributes, and `prefers-reduced-transparency` fallback |
| `UI-DEF-004` | Info | Screenshot Coverage | Authenticated `1440×900` / `768×1024` / `390×844` visual captures pending local Playwright/browser capture | Capture once Playwright is installed locally or during interactive redesign QA |
