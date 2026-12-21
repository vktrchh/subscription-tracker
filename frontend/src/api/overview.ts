import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import dayjs from 'dayjs';
import { USE_MOCKS } from './config';
import { apiClient } from './client';
import { type CalendarDay, type ChargeItem, type ForecastMonth, type OverviewData, mockOverview, mockSaveLimit } from '../mocks/overview';

// Хуки для экрана «Обзор» (#20). Компоненты про моки не знают: они зовут useOverview() / useSaveLimit(),
// а откуда данные, решает USE_MOCKS (src/api/config.ts).

const KEY = ['overview'] as const;

// Формы ответов бэка взяла из кода backend/calc (views.py, services.py, domain/forecast.py), в OpenAPI их пока нет.
// моментик: когда появится схема, заменить на типы из schema.d.ts.
type SummaryDto = {
  total: string;
  year_total: string;
  currency: string;
  limit: string | null;
  over_limit: string;
  stale_rate: boolean;
  stale_rate_date: string | null;
};
type ForecastDto = { month: string; total: string; count: number; currency: string };
type CalendarDto = { date: string; subscription_id: number; name: string; amount: string; currency: string };

async function fetchReal(): Promise<OverviewData> {
  // Горизонт прогноза берём 12 месяцев, потому что экран сам выбирает 1–12 и обрезает (HLD 6.2: 1..12).
  const [summary, forecast, calendar] = await Promise.all([
    apiClient<SummaryDto>('/summary'),
    apiClient<ForecastDto[]>('/forecast?months=12'),
    apiClient<CalendarDto[]>('/calendar'),
  ]);

  // Календарь приходит плоским списком событий, а у нас полоска по дням. Тут только группировка, денег не считаем.
  // моментик: в календаре бэка нет категории, состава общей подписки и данных про пробный период,
  // поэтому категория пустая, а «общая» и триал в реальных данных пока не показываются. Спросить у Вики.
  const byDate = new Map<string, ChargeItem[]>();
  for (const e of calendar) {
    const item: ChargeItem = {
      id: e.subscription_id,
      name: e.name,
      category: '',
      amount: e.amount,
      currency: e.currency,
      isShared: false,
      members: [],
    };
    byDate.set(e.date, [...(byDate.get(e.date) ?? []), item]);
  }
  const days: CalendarDay[] = Array.from({ length: 30 }, (_, i) => {
    const date = dayjs().add(i, 'day').format('YYYY-MM-DD');
    return { date, items: byDate.get(date) ?? [] };
  });

  return {
    baseCurrency: summary.currency,
    monthTotal: summary.total,
    yearTotal: summary.year_total,
    limit: summary.limit,
    // Бэк шлёт "0.00", когда превышения нет, а экрану нужен null.
    overLimit: Number(summary.over_limit) > 0 ? summary.over_limit : null,
    staleRate: summary.stale_rate,
    staleRateDate: summary.stale_rate_date,
    calendar: days,
    forecast: forecast.map<ForecastMonth>(({ month, total, count }) => ({ month, total, count })),
  };
}

export function useOverview() {
  const qc = useQueryClient();
  return useQuery({
    queryKey: KEY,
    // В режиме моков кладём в кэш один раз и дальше меняем его руками (см. useSaveLimit).
    queryFn: () => (USE_MOCKS ? Promise.resolve(qc.getQueryData<OverviewData>(KEY) ?? mockOverview) : fetchReal()),
  });
}

export function useSaveLimit() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: async (limit: string | null) => {
      if (USE_MOCKS) return limit;
      // моментик: эндпоинта PUT /settings/limit на бэке пока нет, тело запроса придумала сама ({"limit": "4000.00" | null}).
      await apiClient('/settings/limit', { method: 'PUT', body: JSON.stringify({ limit }) });
      return limit;
    },
    onSuccess: (limit) => {
      if (USE_MOCKS) {
        qc.setQueryData<OverviewData>(KEY, (prev) => mockSaveLimit(prev ?? mockOverview, limit));
      } else {
        // На настоящем бэке пересчёт (сумма превышения) делает он, так что просто перезапрашиваем.
        void qc.invalidateQueries({ queryKey: KEY });
      }
    },
  });
}
