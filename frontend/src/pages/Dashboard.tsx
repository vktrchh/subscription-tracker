import { SimpleGrid, Stack, Title } from '@mantine/core';
import { mockOverview } from '../mocks/overview';
import { ru } from '../i18n/ru';
import { CalendarStrip } from './dashboard/CalendarStrip';
import { ForecastCard } from './dashboard/ForecastCard';
import { SummaryCard } from './dashboard/SummaryCard';

// Экран «Обзор» (задача #20). Пока всё на моках: см. src/mocks/overview.ts.
// Когда бэк сделает /summary, /forecast и /calendar, тут надо заменить mockOverview на запросы через TanStack Query.
export function Dashboard() {
  const data = mockOverview;

  return (
    <Stack gap="lg">
      <Title order={2}>{ru.nav.dashboard}</Title>
      {/* На телефоне всё в одну колонку, на широком экране — в две. */}
      <SimpleGrid cols={{ base: 1, md: 2 }} spacing="lg">
        <Stack gap="lg">
          <SummaryCard data={data} />
          <ForecastCard months={data.forecast} currency={data.baseCurrency} />
        </Stack>
        <CalendarStrip days={data.calendar} />
      </SimpleGrid>
    </Stack>
  );
}
