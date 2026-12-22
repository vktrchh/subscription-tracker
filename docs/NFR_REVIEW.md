# NFR Compliance Review (Issue #26)

**Reviewer:** shellervalmiro2  
**Branch:** issue-26-nfr-review  
**Date:** December 2026  
**Scope:** Frontend, usability, data formatting, and cross-module integration verification.  
Backend performance, security internals, and logging are verified by the backend team (вктрч, Alisa).

---

## Summary

| Area | Status | Notes |
|---|---|---|
| NF_Usab_1 — Russian interface | ✅ Pass (with minor findings) | 2 English strings in Reports |
| NF_Usab_2 — Width 360–1920 px | ✅ Pass | Tested mobile & desktop |
| NF_Data_1 — Decimal precision | ✅ Pass | 2 decimals everywhere |
| NF_Data_2 — UTC / Europe/Moscow display | ⚠️ Partial | Subscriptions table uses US date format |
| NF_Rel_3 — Clear result of each operation | ✅ Pass (frontend) | Save / export / validation work; backend error paths pending |
| NF_Sec_1–3 | ⚠️ Partial | HTTPS configured (#25); auth currently mocked |
| Module boundaries | ⚠️ Open | Subscriptions & Reports still use mock data |
| NF_Perf_1–4, NF_Log_1–2 | ⏳ Backend scope | Left to вктрч / Alisa |

---

## NF_Usab_1 — Russian interface

- [x] Login page — Russian
- [x] Register page — Russian; validation messages in Russian
- [x] Dashboard — Russian (summary card, limit warning, forecast, calendar)
- [x] Subscriptions — Russian (table headers, statuses, filters, form, actions menu)
- [x] Shared subscriptions — Russian
- [x] Settings — Russian (toggle, save button, success alert)
- [ ] Reports — leftover English:
  - XLSX alert: `"XLSX export functionality will be connected to the backend later."`
  - Bar chart month labels: `Aug, Sep, Oct, Nov, Dec`
  - Pie chart legend uses English category names from mock data (`Entertainment`, `Work`, `Utilities`, `Uncategorized`)

## NF_Usab_2 — Responsive layout (360–1920 px)

- [x] Desktop 1920px — layout centered and clean
- [x] Mobile 360px — mobile bottom navigation pill appears; tables scroll horizontally without breaking page layout; modals fit
- [x] `Table.ScrollContainer` used in Subscriptions table

## NF_Data_1 — Decimal precision

- [x] Dashboard: `4 890,50 ₽`, `58 686,00 ₽`, `299,00 ₽`
- [x] Shared: `566,68 ₽`, `1 700,00 ₽`, `134,50 ₽`
- [x] Subscriptions: `15.99 USD`, `100.00 USD`

## NF_Data_2 — Dates (UTC storage / Europe/Moscow display)

- [x] Dashboard calendar and "Курс валют ... на 20 декабря 2026" — Russian locale
- [ ] Subscriptions table shows `12/15/2026`, `12/20/2026`, `1/10/2027` — US format (should be `ru-RU`, e.g. `15.12.2026`)
- [ ] UTC storage confirmation — backend scope

## NF_Rel_1–3 — Reliability and operation results

- [x] Settings save → `"Успех / Настройки успешно сохранены!"`
- [x] CSV export downloads `subscription_report.csv`
- [x] Form validation messages are clear and localized
- [x] Register button disabled until form is valid
- [ ] Currency fallback and notification persistence on backend failure — backend scope (вктрч / Alisa)

## NF_Sec_1–3 — Security

- [x] HTTPS configured in `nginx/default.conf` (HTTP 80 → 301 → HTTPS 443, self-signed certs in `nginx/certs/`)
- [ ] Local HTTPS re-verification — Docker Desktop was not running during this review; earlier #25 verification confirmed redirect and proxy work
- [ ] **Auth is currently mocked:** `frontend/src/api/config.ts` has `USE_MOCKS = true`. `Login.tsx` and `Register.tsx` take the mock branch and accept any credentials.
- [ ] Backend has no `/auth/login`, `/auth/register`, `/auth/logout` endpoints yet (`git grep` in `backend/` returned nothing).
- [ ] Password hashing and cross-user subscription access control — backend scope

## NF_Log_1–2 — Audit log / exchange-rate log

- [ ] Backend scope — вктрч / Alisa

## Module boundaries (public services only)

`git grep -n "from '.*mocks/" frontend/src/pages frontend/src/components`:

- **Runtime mock data still used in production pages:**
  - `frontend/src/pages/Subscriptions.tsx:7` — `mockSubscriptions`
  - `frontend/src/pages/Reports.tsx:8` — `mockCategoryData, mockMonthlyData`
- **Type-only imports (`import type`) — acceptable:**
  - `Shared.tsx`, `dashboard/CalendarStrip.tsx`, `dashboard/ForecastCard.tsx`, `dashboard/SummaryCard.tsx`, `shared/InvitationCard.tsx`, `shared/SharedCard.tsx`, `shared/SplitModal.tsx`, `shared/splitMath.ts`
- Dashboard and Shared already go through API hooks (`src/api/overview.ts`, `src/api/shared.ts`) with the `USE_MOCKS` switch.
- **Finding:** Subscriptions (#19) and Reports (#23) were built before backend endpoints existed and were not switched to `apiClient`. Module-boundary criterion remains open until wired to `/api/v1/subscriptions` and report endpoints.

## Notes

- `http proxy error: /api/v1/auth/logout` in Vite console is expected while backend is not running — proxy is configured correctly, Django simply isn't listening on `:8000`.
- Backend endpoints `/summary`, `/forecast`, `/calendar`, `/settings/limit` are consumed by Dashboard via `api/overview.ts`; `/auth/*` and `/me` are not implemented on backend yet.