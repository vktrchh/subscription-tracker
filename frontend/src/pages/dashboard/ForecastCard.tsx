import { SegmentedControl, Stack, Text, Title } from '@mantine/core';
import dayjs from 'dayjs';
import { useState } from 'react';
import { Bar, BarChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts';
import { formatMoney } from '../../components/money';
import { palette } from '../../theme';
import type { ForecastMonth } from '../../mocks/overview';

// Прогноз: сумма и количество списаний по месяцам (F_Calc_8–F_Calc_10).
// Горизонт делаю от 1 до 12 месяцев. В задаче #20 написано не расширять до 24, пока не решат
// расхождение F_Calc_8 / NF_Perf_2 (это задача #27 у Вики). Кнопки 3/6/12 — просто удобные
// значения из диапазона 1–12.
// моментик: в хлд сказано "от 1 до 12", а не "только 3, 6 или 12". Может, нужен выбор любого числа?
const horizons = ['3', '6', '12'];

export function ForecastCard({ months, currency }: { months: ForecastMonth[]; currency: string }) {
  const [horizon, setHorizon] = useState('6');
  const data = months.slice(0, Number(horizon)).map((m) => ({
    ...m,
    label: dayjs(m.month + '-01').format('MMM'),
    // Для столбика нужно число, а в подсказке показываем исходную строку.
    value: Number(m.total),
  }));

  return (
    <Stack gap="md" p="lg" style={{ background: palette.card, borderRadius: 28 }}>
      <Title order={3}>Прогноз расходов</Title>
      <SegmentedControl
        fullWidth
        value={horizon}
        onChange={setHorizon}
        data={horizons.map((h) => ({ value: h, label: `${h} мес.` }))}
        aria-label="Горизонт прогноза"
      />
      <div style={{ width: '100%', height: 240 }}>
        <ResponsiveContainer>
          <BarChart data={data} margin={{ top: 8, right: 0, left: 0, bottom: 0 }}>
            <CartesianGrid vertical={false} stroke="#3d3d3d" />
            <XAxis dataKey="label" tickLine={false} axisLine={false} tick={{ fill: '#aaa', fontSize: 12 }} />
            <YAxis hide />
            <Tooltip
              cursor={{ fill: 'rgba(255,255,255,0.05)' }}
              contentStyle={{ background: '#1b1b1b', border: 'none', borderRadius: 12 }}
              formatter={(_v, _n, item) => [
                `${formatMoney(item.payload.total, currency)}, списаний: ${item.payload.count}`,
                dayjs(item.payload.month + '-01').format('MMMM YYYY'),
              ]}
              labelFormatter={() => ''}
            />
            <Bar dataKey="value" fill={palette.lime} radius={[10, 10, 10, 10]} />
          </BarChart>
        </ResponsiveContainer>
      </div>
      <Text size="sm" c="dimmed">
        Нажмите на столбик, чтобы увидеть сумму и число списаний за месяц.
      </Text>
    </Stack>
  );
}
