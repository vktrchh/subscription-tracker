// Проверка того, что пользователь ввёл в поле «Месячный лимит» (F_Calc_12).
// моментик: в хлд нет правил для лимита (можно ли 0, есть ли максимум). В ФС они, скорее всего, есть,
// а ФС у нас нет. Пока сделала так: больше нуля, не больше 9 знаков до запятой, до двух знаков после.
// Когда прочитаем ФС, поправить тут и тексты ошибок.
// Ошибки валидации с бэка (400, поле fields) потом тоже надо показывать под этим полем.

export type LimitCheck = { ok: true; value: string } | { ok: false; error: string };

export function checkLimit(raw: string): LimitCheck {
  const text = raw.trim().replace(/\s/g, '').replace(',', '.');
  if (text === '') return { ok: false, error: 'Введите сумму лимита' };
  if (!/^\d{1,9}(\.\d{1,2})?$/.test(text)) {
    return { ok: false, error: 'Введите сумму числом, не больше двух знаков после запятой' };
  }
  const [whole, frac = ''] = text.split('.');
  const normalized = `${whole}.${frac.padEnd(2, '0')}`;
  if (Number(normalized) <= 0) return { ok: false, error: 'Лимит должен быть больше нуля' };
  // Деньги храним строкой с двумя знаками, как в хлд (п. 6.1).
  return { ok: true, value: normalized };
}
