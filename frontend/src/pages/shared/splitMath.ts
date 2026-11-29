import type { Member, SplitMethod } from '../../mocks/shared';

// Проверка того, что владелец ввёл в окне «Способ деления» (F_Share_5–F_Share_10).
// Бэк в любом случае проверит сам и вернёт 400 validation_error со списком полей (хлд, п. 6.1),
// это надо будет показать под нужными полями. Здесь проверка нужна, чтобы человек видел ошибку сразу,
// пока печатает, и не ждал ответа сервера. Деление и округление тут не считаем, это дело бэка.
// моментик: допустимые границы (минимальный вес, можно ли 0% или 0 ₽ участнику) в хлд не описаны.
// Пока: вес — целое больше 0, процент — больше 0, сумма — не меньше 0.

export type RowErrors = Record<number, string>;
export type SplitCheck = { rowErrors: RowErrors; totalError: string | null; totalText: string | null };

const hundredths = (s: string) => Math.round(Number(s.replace(',', '.')) * 100);
const decimal2 = /^\d{1,9}([.,]\d{1,2})?$/;

export function checkSplit(method: SplitMethod, price: string, people: Member[], values: Record<number, string>): SplitCheck {
  const rowErrors: RowErrors = {};
  if (method === 'equal') return { rowErrors, totalError: null, totalText: null };

  let sum = 0;
  for (const m of people) {
    const raw = (values[m.userId] ?? '').trim();
    if (raw === '') {
      rowErrors[m.userId] = 'Введите значение';
      continue;
    }
    if (method === 'shares') {
      if (!/^\d{1,6}$/.test(raw) || Number(raw) <= 0) rowErrors[m.userId] = 'Целое число больше 0';
      else sum += Number(raw);
    } else {
      if (!decimal2.test(raw)) rowErrors[m.userId] = 'Число, не больше двух знаков после запятой';
      else if (method === 'percent' && Number(raw.replace(',', '.')) <= 0) rowErrors[m.userId] = 'Процент должен быть больше 0';
      else sum += hundredths(raw);
    }
  }

  const hasRowErrors = Object.keys(rowErrors).length > 0;
  if (method === 'percent' && !hasRowErrors && sum !== 10000) {
    const text = `${(sum / 100).toLocaleString('ru-RU')} %`;
    return { rowErrors, totalText: `Сумма: ${text}`, totalError: `Проценты в сумме дают ${text}, а должны давать 100 %` };
  }
  if (method === 'exact' && !hasRowErrors && sum !== hundredths(price)) {
    const text = (sum / 100).toLocaleString('ru-RU', { minimumFractionDigits: 2, maximumFractionDigits: 2 });
    const need = (hundredths(price) / 100).toLocaleString('ru-RU', { minimumFractionDigits: 2, maximumFractionDigits: 2 });
    return { rowErrors, totalText: `Сумма: ${text}`, totalError: `Суммы в итоге дают ${text}, а должны давать ${need} (цену подписки)` };
  }
  return { rowErrors, totalError: null, totalText: null };
}

export const methodLabels: Record<SplitMethod, string> = {
  equal: 'Поровну',
  shares: 'По долям',
  percent: 'По процентам',
  exact: 'Точными суммами',
};

export const unitHint: Record<SplitMethod, string> = {
  equal: '',
  shares: 'доля',
  percent: '%',
  exact: 'сумма',
};
