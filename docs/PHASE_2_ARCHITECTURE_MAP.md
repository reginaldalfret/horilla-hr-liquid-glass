# Phase 2 — Technical Architecture & Dependency Map

## Request Pipeline (28 Middleware Classes)
`RequestIDMiddleware` → `SecurityMiddleware` → `WhiteNoiseMiddleware` → `GZipMiddleware` → `SessionMiddleware` → `CommonMiddleware` → `CorsMiddleware` → `HistoryRequestMiddleware` → `DefaultLanguageMiddleware` → `LocaleMiddleware` → `CsrfViewMiddleware` → `AuthenticationMiddleware` → `MessageMiddleware` → `XFrameOptionsMiddleware` → `CompanyMiddleware` → `ForcePasswordChangeMiddleware` → `TwoFactorAuthMiddleware` → `RegistrationRequiredMiddleware` → `AccessibilityMiddleware` → `MethodNotAllowedMiddleware` → `SVGSecurityMiddleware` → `MissingParameterMiddleware` → `BulkDeleteSummaryMiddleware` → `ExportDownloadCookieMiddleware` → `ExportOptionsMiddleware` → `AuditlogMiddleware` → `AxesMiddleware` → `Fail2BanMiddleware`

## Template & Override Hierarchy
- **Primary Theme Layer:** `horilla_theme/templates/` (**165 templates** — overrides legacy `templates/`, **43 templates**)
- **Largest App Template Trees:** `recruitment` (98), `employee` (77), `base` (51), `pms` (50), `asset` (37), `horilla_views` (35), `onboarding` (26), `project` (21), `biometric` (21)
- **Central Shell & Reusable CBV Components:**
  - `horilla_theme/templates/index.html` (master shell, CSS/JS loader, dynamic 13-theme color override)
  - `horilla_theme/templates/horilla_theme/components/header.html`
  - `horilla_theme/templates/horilla_theme/components/sidebar.html` (63 KB)
  - `horilla_theme/templates/horilla_theme/components/dashboard.html` & `dashboard_tiles.html`
  - `horilla_theme/templates/generic/`: `horilla_list_table.html`, `horilla_nav.html`, `horilla_card.html`, `horilla_profile_view.html`, `horilla_tabs.html`, `modern_filter_panel.html`, `delete_confirmation.html`, `form.html`, `quick_actions.html`

## Frontend JS & CSS Dependencies
- **Styling:** `horilla_theme/static/horilla_theme/assets/css/{tailwind.css, global.css, dark.css, v1_styles.css, onboarding.css}` + `static/build/css/{style.min.css, bootstrap.min.css, sweetalert2.min.css, summernote-lite.min.css, orgChart.css, driver.min.css, pivottable.min.css}`
- **Runtime JS:** `tailwindcdn.js` (deferred JIT), `alpine.min.js`, `htmx.min.js`, `_hyperscript.min.js`, `jquery.min.js`, `htmxSelect2.js`, `chart.js`, `apexcharts.min.js`, `moment-with-locales.min.js`, `sweetAlert.js`, `summernote-lite.min.js`, `driver.js`
- **Fonts:** Inter (`inter-font-style.css`), Plus Jakarta Sans (`plus-jakarta-sans-font-style.css`), FontAwesome, Ionicons

## REST API Layer (`horilla_api`)
- **Auth:** `horilla_api.authentication.TenantScopedJWTAuthentication`
- **Permissions:** `IsAuthenticated` (default)
- **Pagination:** `PageNumberPagination` (`PAGE_SIZE = 20`)
- **Throttling:** `anon: 60/min`, `user: 600/min`, `login: 12/min`, `bulk: 6/min`
- **Apps:** 18 URL modules under `horilla_api/api_urls/` (attendance, auth, base, employee, leave, payroll, pms, recruitment, asset, helpdesk, etc.)
