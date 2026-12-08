import dayjs from 'dayjs';

// ВАЖНО: это временные данные-заглушки. Настоящих эндпоинтов /summary, /forecast и /calendar пока нет,
// а в хлд (п. 6.2) написано только что они делают, но не написано, какие поля в ответе.
// Поэтому структуру придумала сама, ориентируясь на задачу #20.
// моментик: когда бэк выложит схему OpenAPI, надо выкинуть этот файл и взять типы из src/api/schema.d.ts
// (по задаче #17 типы руками не пишем).
//
// Деньги тут строками с двумя знаками после запятой, как в хлд (п. 6.1), а все расчёты
// (сумма превышения, итоги по месяцам) считает бэк, в интерфейсе их не считаем.

export type ChargeItem = {
  id: number;
  name: string;
  category: string;
  amount: string;
  currency: string;
  // Если подписка общая, тут лежит именно доля пользователя, а не полная цена.
  isShared: boolean;
  members: string[];
  // Если у подписки идёт пробный период, бэк отдаёт дату его конца и цену после него (F_Calc_5).
  // В поле amount при этом уже лежит эффективная стоимость (во время триала), её считает бэк.
  trialEndsOn?: string;
  priceAfterTrial?: string;
};

export type CalendarDay = { date: string; items: ChargeItem[] };
export type ForecastMonth = { month: string; total: string; count: number };

export type OverviewData = {
  baseCurrency: string;
  monthTotal: string;
  // моментик: в ответе бэка /summary суммы за год нет (в хлд F_Calc_3 про месяц). Считать в интерфейсе нельзя (#17),
  // поэтому поле необязательное: если бэк не отдал, строку «В год» просто не показываем.
  yearTotal: string | null;
  limit: string | null;
  overLimit: string | null;
  // Курс неактуален (F_Calc_7). Бэк сейчас отдаёт только true/false (stale_rate), без даты,
  // поэтому дата необязательная: в моках она есть, в реальных данных пока нет.
  staleRate: boolean;
  staleRateDate: string | null;
  calendar: CalendarDay[];
  forecast: ForecastMonth[];
};

const d = (offset: number) => dayjs().add(offset, 'day').format('YYYY-MM-DD');

export const mockOverview: OverviewData = {
  baseCurrency: 'RUB',
  monthTotal: '4890.50',
  yearTotal: '58686.00',
  limit: '4000.00',
  overLimit: '890.50',
  staleRate: true,
  staleRateDate: dayjs().subtract(2, 'day').format('YYYY-MM-DD'),
  calendar: Array.from({ length: 30 }, (_, i) => ({ date: d(i), items: [] as ChargeItem[] })).map((day, i) => {
    const byDay: Record<number, ChargeItem[]> = {
      0: [{ id: 1, name: 'Яндекс Плюс', category: 'Развлечения', amount: '299.00', currency: 'RUB', isShared: false, members: [] }],
      2: [{ id: 2, name: 'Netflix', category: 'Развлечения', amount: '5.99', currency: 'USD', isShared: true, members: ['А', 'В', 'К'] }],
      5: [
        { id: 3, name: 'iCloud 200 ГБ', category: 'Хранилище', amount: '149.00', currency: 'RUB', isShared: false, members: [] },
        { id: 4, name: 'Spotify Family', category: 'Музыка', amount: '233.25', currency: 'RUB', isShared: true, members: ['А', 'Ш', 'В', 'К'] },
      ],
      9: [{ id: 5, name: 'ChatGPT', category: 'Работа', amount: '20.00', currency: 'USD', isShared: false, members: [] }],
      14: [{ id: 6, name: 'Тренажёрный зал', category: 'Спорт', amount: '2500.00', currency: 'RUB', isShared: false, members: [] }],
      21: [{ id: 7, name: 'Кинопоиск', category: 'Развлечения', amount: '0.00', currency: 'RUB', isShared: false, members: [], trialEndsOn: d(21), priceAfterTrial: '399.00' }],
    };
    return { ...day, items: byDay[i] ?? [] };
  }),
  forecast: Array.from({ length: 12 }, (_, i) => ({
    month: dayjs().add(i, 'month').format('YYYY-MM'),
    total: (4600 + ((i * 377) % 900) + (i % 3) * 50.5).toFixed(2),
    count: 6 + (i % 4),
  })),
};

// ВРЕМЕННО: притворяемся бэком, когда пользователь меняет лимит.
// Сумму превышения в реальности считает бэк (в интерфейсе деньги не считаем, см. задачу #17),
// а тут пришлось посчитать самой, потому что бэка нет. Считаю в копейках целыми числами,
// чтобы не было ошибок округления. Когда появится PUT /settings/limit, удалить эту функцию.
const toCents = (v: string) => Math.round(Number(v) * 100);
const fromCents = (c: number) => (c / 100).toFixed(2);

export function mockSaveLimit(data: OverviewData, limit: string | null): OverviewData {
  if (limit === null) return { ...data, limit: null, overLimit: null };
  const over = toCents(data.monthTotal) - toCents(limit);
  return { ...data, limit, overLimit: over > 0 ? fromCents(over) : null };
}
