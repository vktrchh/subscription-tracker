import { SimpleGrid, Stack, Title } from '@mantine/core';
import { useDisclosure } from '@mantine/hooks';
import { useState } from 'react';
import { mockOverview, mockSaveLimit } from '../mocks/overview';
import { ru } from '../i18n/ru';
import { CalendarStrip } from './dashboard/CalendarStrip';
import { ForecastCard } from './dashboard/ForecastCard';
import { LimitModal } from './dashboard/LimitModal';
import { SummaryCard } from './dashboard/SummaryCard';

// Экран «Обзор» (задача #20). Пока всё на моках: см. src/mocks/overview.ts.
// моментик: когда бэк сделает /summary, /forecast и /calendar, надо заменить useState с моками
// на запросы через TanStack Query. Состояния «загрузка» и «ошибка» экрана пока не сделаны,
// потому что без запросов их не из чего показывать.
export function Dashboard() {
  const [data, setData] = useState(mockOverview);
  const [limitOpened, limitModal] = useDisclosure(false);

  return (
    <Stack gap="lg">
      <Title order={2}>{ru.nav.dashboard}</Title>
      {/* На телефоне всё в одну колонку, на широком экране — в две. */}
      <SimpleGrid cols={{ base: 1, md: 2 }} spacing="lg">
        <Stack gap="lg">
          <SummaryCard data={data} onEditLimit={limitModal.open} />
          <ForecastCard months={data.forecast} currency={data.baseCurrency} />
        </Stack>
        <CalendarStrip days={data.calendar} />
      </SimpleGrid>

      {/* key нужен, чтобы окно при каждом открытии начинало с текущего лимита. */}
      <LimitModal
        key={String(limitOpened) + data.limit}
        opened={limitOpened}
        onClose={limitModal.close}
        currentLimit={data.limit}
        currency={data.baseCurrency}
        onSave={(limit) => setData((prev) => mockSaveLimit(prev, limit))}
      />
    </Stack>
  );
}
