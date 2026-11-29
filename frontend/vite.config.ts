import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';

// Тут сделала прокси: все запросы на /api dev-сервер сам перекидывает на бэкенд.
// В хлд (п. 3.1) написано, что на проде это делает nginx, чтобы фронт и апи сидели
// на одном домене и сессионные куки работали без возни с CORS. Ну и мы локально
// делаем то же самое, чтобы потом ничего не ломалось при переезде на nginx.
export default defineConfig({
  plugins: [react()],
  server: {
    port: 5173,
    proxy: {
      '/api': {
        // моментик: в хлд не сказано, на каком порту будет бэк в докере (там задача #2 ещё не сделана).
        // Поставила обычный джанговский localhost:8000, можно поменять через VITE_BACKEND_URL.
        // Когда будет docker compose — надо сверить.
        target: process.env.VITE_BACKEND_URL ?? 'http://localhost:8000',
        changeOrigin: true,
      },
    },
  },
});
