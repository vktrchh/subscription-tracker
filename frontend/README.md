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
