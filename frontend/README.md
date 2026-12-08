# Frontend — Трекер подписок

React 18 + TypeScript 5 + Vite 5, Mantine 7, TanStack Query, Recharts (HLD, раздел 2.1).

## Запуск

```bash
cd frontend
npm install
npm run dev        # http://localhost:5173, запросы /api проксируются на бэкенд (по умолчанию localhost:8000)
```

## Команды

| Команда | Что делает |
|---|---|
| `npm run dev` | dev-сервер |
| `npm run build` | проверка типов (`tsc`) + сборка |
| `npm run lint` | ESLint |
| `npm run typecheck` | только `tsc` |
| `npm run gen:api` | генерирует `src/api/schema.d.ts` из OpenAPI бэкенда (`OPENAPI_URL` — адрес схемы, по умолчанию `http://localhost:8000/api/schema/`) |

Типы API не пишем руками — только генерируем (см. задачу #17).


## Что сейчас на моках, а что на настоящем API

Один переключатель: `src/api/config.ts` (переменная `VITE_USE_MOCKS`). По умолчанию включены **моки**.
Чтобы пойти на настоящий бэк: создать `frontend/.env.local` со строкой `VITE_USE_MOCKS=false` и перезапустить `npm run dev`.

| Экран | Хуки | Что нужно от бэка |
|---|---|---|
| Обзор (#20) | `src/api/overview.ts` | `/summary`, `/forecast`, `/calendar` реально есть в коде `backend/calc`, но не подключены в `config/urls.py`; `PUT /settings/limit` ещё нет |
| Общие подписки (#21) | `src/api/shared.ts` | HTTP-эндпоинтов нет вообще (share, members, leave, invitations, split); ещё нужен эндпоинт со списком общих подписок и приглашений (в хлд его нет, в коде предположен `GET /shared`) |
| Вход / регистрация | `context/AuthContext.tsx` | пока фейковый вход, эндпоинты `accounts` пустые; без настоящей сессии запросы к бэку вернут 401/403 |
| Подписки, Отчёты, Настройки | — | заглушки Шеллера (#19, #22, #23), не трогали |

Что в данных бэка отличается от моков (на экранах это уже учтено): в `/summary` нет суммы за год и даты курса (только `stale_rate: true/false`),
в `/calendar` нет категории, состава общей подписки и данных про пробный период. Подробности в комментариях «моментик» в `src/api/*.ts`.
