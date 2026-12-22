# Liquid Glass Wave 1 — Global Application Shell Implementation

## Branch & Scope
- **Git Branch:** `feature/liquid-glass-wave-1` (branched cleanly from `2.0`; zero business logic, model, migration, or RBAC modifications)
- **Files Changed:**
  1. `static/css/liquid_glass.css` (**new**, 9,069 bytes) — complete `--lg-*` token system + global shell, header, sidebar, dropdown, focus, responsive, and accessibility fallback layer
  2. `horilla_theme/templates/index.html` (**1 line added**) — `<link rel="stylesheet" href="{% static 'css/liquid_glass.css' %}?v=1">` placed immediately before `</head>` (after `tailwind.css`, `dark.css`, `global.css`, `v1_styles.css`, and the dynamic 13-theme `<style>` block)

## Design Token Architecture (`--lg-*`)
- **Theme-Aware Accent Bindings:** Derives `--lg-accent`, `--lg-accent-strong`, `--lg-accent-deep`, `--lg-accent-soft`, and `--lg-accent-glow` directly from Horilla's dynamic `--primary-600/700/800` variables via CSS `color-mix()` — automatically adapting across all **13 Horilla color themes** without hardcoding a single palette.
- **Surfaces (Light & Dark):** `--lg-canvas-bg`, `--lg-surface`, `--lg-surface-strong`, `--lg-surface-sidebar`, `--lg-surface-header`, `--lg-surface-hover`, `--lg-surface-active`, `--lg-surface-solid`.
- **Optical & Elevation:** `--lg-blur` (`blur(22px) saturate(180%)`), `--lg-blur-light`, `--lg-border`, `--lg-border-subtle`, `--lg-highlight` (specular top inset), `--lg-shadow-sm/md/lg`.
- **Geometry & Motion:** `--lg-radius-sm/md/lg/pill`, `--lg-ease`, `--lg-duration-fast/base`, `--lg-focus-ring`.

## Shell Components Upgraded
- **Global Canvas (`body`):** Subtle ambient mesh gradient tinted by the active Horilla theme accent (light & dark variants).
- **Header (`#mainHeader.oh-main-header`):** Frosted translucent glass bar, soft bottom hairline border, refined button hover elevation/glow, frosted dropdown panels.
- **Sidebar (`#sidebar`, `#sidebarFlyout`):** Floating translucent glass rail (preserves Horilla's `4rem` collapsed → `13rem` expanded/pinned geometry), glass flyout menu, accent-tinted pill active indicator (`inset 3px 0 0 var(--lg-accent)`).
- **Accessibility & Fallbacks:**
  - `@supports not (backdrop-filter: blur(1px))` solid surface fallback
  - `@media (prefers-reduced-transparency: reduce)` solid surface fallback
  - `@media (prefers-reduced-motion: reduce)` minimal transition duration
  - `.dropdown-wrapper:focus-within .dropdown-content` keyboard access
  - High-visibility `:focus-visible` ring using `--lg-focus-ring`

## Deployment Step Executed
- `python manage.py collectstatic --noinput` → copied & post-processed `liquid_glass.css` (`1 static file copied, 5338 unmodified, 5011 post-processed`).
- Restarted Horilla via `./scripts/stop.sh && ./scripts/start.sh` to flush Django's in-memory template cache.
