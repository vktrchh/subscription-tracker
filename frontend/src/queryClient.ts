import { QueryClient } from '@tanstack/react-query';

// Общие настройки кэша (HLD 2.1: TanStack Query — единообразное кэширование
// и состояния загрузки/ошибки для всех экранов).
export const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      staleTime: 30_000,
      // ВОПРОС: сколько повторов при ошибке? 401/403/404 повторять бессмысленно.
      // Пока 1 повтор; когда Valmiro сделает единый error envelope (#17) — отфильтровать по коду.
      retry: 1,
      refetchOnWindowFocus: false,
    },
  },
});
