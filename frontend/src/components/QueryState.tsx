import { Alert, Button, Center, Loader, Stack } from '@mantine/core';
import type { ReactNode } from 'react';
import type { ApiError } from '../api/client';

type Props = {
  isLoading: boolean;
  error: unknown;
  onRetry: () => void;
  children: ReactNode;
};

// Общая обёртка для экранов с запросами: пока грузится показывает крутилку, при ошибке — сообщение и «Повторить».
// моментик: текст ошибки берём из поля detail (формат ошибок из хлд, п. 6.1). Если Шеллер сделает общий
// разбор ошибок (#17), можно заменить на его функцию.
export function QueryState({ isLoading, error, onRetry, children }: Props) {
  if (isLoading) {
    return (
      <Center py="xl">
        <Loader />
      </Center>
    );
  }
  if (error) {
    // Если бэк не прислал свой код ошибки, в detail лежит английская заглушка из client.ts, её не показываем.
    const e = error as Partial<ApiError>;
    const detail = e.code ? e.detail : undefined;
    return (
      <Alert color="red" title="Не удалось загрузить данные">
        <Stack gap="sm" align="flex-start">
          {detail ?? 'Что-то пошло не так. Попробуйте ещё раз.'}
          <Button size="xs" variant="white" color="dark" onClick={onRetry}>
            Повторить
          </Button>
        </Stack>
      </Alert>
    );
  }
  return <>{children}</>;
}
