import React from 'react';
import ReactDOM from 'react-dom/client';
import { BrowserRouter } from 'react-router-dom';
import { QueryClientProvider } from '@tanstack/react-query';
import { MantineProvider } from '@mantine/core';
import { Notifications } from '@mantine/notifications';
import { DatesProvider } from '@mantine/dates';
import dayjs from 'dayjs';
import 'dayjs/locale/ru';
import '@fontsource-variable/manrope';
import '@mantine/core/styles.css';
import '@mantine/dates/styles.css';
import '@mantine/notifications/styles.css';
import { App } from './App';
import { queryClient } from './queryClient';
import { theme } from './theme';

// Тут всё собрано в кучу: кэш запросов, тема Mantine, русские даты (неделя с понедельника),
// уведомления и роутер. Порядок обёрток не случайный: роутеру нужен доступ ко всему остальному.
// Без этой строки даты остаются на английском: импорта локали мало, её надо ещё и включить.
dayjs.locale('ru');

ReactDOM.createRoot(document.getElementById('root')!).render(
  <React.StrictMode>
    <QueryClientProvider client={queryClient}>
      {/* Тема только тёмная (так решили по референсам), поэтому переключателя нет и цветовая схема зафиксирована. */}
      <MantineProvider theme={theme} forceColorScheme="dark">
        <DatesProvider settings={{ locale: 'ru', firstDayOfWeek: 1 }}>
          <Notifications position="top-right" />
          <BrowserRouter>
            <App />
          </BrowserRouter>
        </DatesProvider>
      </MantineProvider>
    </QueryClientProvider>
  </React.StrictMode>,
);
