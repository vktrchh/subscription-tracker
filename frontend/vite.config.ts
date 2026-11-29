import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';

// В проде nginx отдаёт статику и проксирует /api/v1 на бэкенд (HLD 3.1).
// Здесь то же самое делает dev-сервер, чтобы клиент и API были на одном origin
// и cookie-сессия работала без CORS.
export default defineConfig({
  plugins: [react()],
  server: {
    port: 5173,
    proxy: {
      '/api': {
        // ВОПРОС: порт и хост бэкенда в docker-compose (задача #2) пока неизвестны.
        // Пока считаем, что Django крутится на localhost:8000 — поправить, когда будет compose.
        target: process.env.VITE_BACKEND_URL ?? 'http://localhost:8000',
        changeOrigin: true,
      },
    },
  },
});
