import { Button, Group, Progress, Stack, Text } from '@mantine/core';
import { IconAlertTriangle } from '@tabler/icons-react';
import dayjs from 'dayjs';
import { formatMoney } from '../../components/money';
import { palette } from '../../theme';
import type { OverviewData } from '../../mocks/overview';

// Большая жёлтая карточка с суммой в месяц и в год. Крупными делаем только цифры:
// длинные русские слова крупным шрифтом на 360 px дали бы горизонтальную прокрутку.
export function SummaryCard({ data, onEditLimit }: { data: OverviewData; onEditLimit: () => void }) {
  const { baseCurrency: cur } = data;
  const hasLimit = data.limit !== null;
  const isOver = data.overLimit !== null;
  // Для полоски лимита нужен процент. Это чисто для отрисовки, поэтому считаю тут;
  // сама сумма превышения приходит с бэка.
  const percent = hasLimit ? Math.min(100, (Number(data.monthTotal) / Number(data.limit)) * 100) : 0;

  return (
    <Stack gap="md" p="lg" style={{ background: palette.yellow, color: palette.onColor, borderRadius: 28 }}>
      <Group justify="space-between" align="flex-start" wrap="nowrap">
        <div>
          <Text size="sm" fw={600} inherit>
            Расходы в месяц
          </Text>
          <Text fw={800} lh={1.1} style={{ fontSize: 'clamp(1.9rem, 8vw, 3rem)' }} inherit>
            {formatMoney(data.monthTotal, cur)}
          </Text>
        </div>
      </Group>
      {data.yearTotal !== null && (
        <Text size="sm" fw={600} inherit>
          В год: {formatMoney(data.yearTotal, cur)}
        </Text>
      )}

      {data.staleRate && (
        // Про неактуальный курс пишем словами, а не только цветом (F_Calc_7).
        <Text
          size="xs"
          fw={700}
          px={12}
          py={6}
          style={{ background: palette.onColor, color: 'white', borderRadius: 16, alignSelf: 'flex-start' }}
        >
          Курс валют неактуален{data.staleRateDate ? `, взят на ${dayjs(data.staleRateDate).format('D MMMM YYYY')}` : ''}
        </Text>
      )}

      <Stack gap={6}>
        <Group justify="space-between" wrap="nowrap">
          <Text size="sm" fw={600} inherit>
            {hasLimit ? `Лимит на месяц: ${formatMoney(data.limit!, cur)}` : 'Месячный лимит не задан'}
          </Text>
          <Button size="compact-sm" color="dark" onClick={onEditLimit}>
            {hasLimit ? 'Изменить' : 'Задать'}
          </Button>
        </Group>
        {hasLimit && <Progress value={percent} color="dark" size="md" aria-label="Расходы относительно лимита" />}
        {isOver && (
          <Group gap={6} wrap="nowrap" align="flex-start">
            <IconAlertTriangle size={18} style={{ flexShrink: 0, marginTop: 2 }} />
            <Text size="sm" fw={700} inherit>
              Лимит превышен на {formatMoney(data.overLimit!, cur)}
            </Text>
          </Group>
        )}
      </Stack>
    </Stack>
  );
}
