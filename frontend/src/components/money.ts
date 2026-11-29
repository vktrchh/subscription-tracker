// Деньги с бэка приходят строкой "1234.50". Для показа превращаем в "1 234,50 ₽".
// Само число тут только форматируем, ничего не считаем (по задаче #17 расчёты в интерфейсе не нужны).
const symbols: Record<string, string> = { RUB: '₽', USD: '$', EUR: '€' };

export function formatMoney(value: string, currency: string): string {
  const num = Number(value);
  const text = num.toLocaleString('ru-RU', { minimumFractionDigits: 2, maximumFractionDigits: 2 });
  return `${text} ${symbols[currency] ?? currency}`;
}
