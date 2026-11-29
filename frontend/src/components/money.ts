// Деньги с бэка приходят строкой "1234.50". Для показа превращаем в "1 234,50 ₽".
// Само число тут только форматируем, ничего не считаем (по задаче #17 расчёты в интерфейсе не нужны).
const symbols: Record<string, string> = { RUB: '₽', USD: '$', EUR: '€' };

// Символ валюты по коду (RUB → ₽). Нужен и в подписях к полям, а не только в суммах.
export function currencySymbol(code: string): string {
  return symbols[code] ?? code;
}

export function formatMoney(value: string, currency: string): string {
  const num = Number(value);
  const text = num.toLocaleString('ru-RU', { minimumFractionDigits: 2, maximumFractionDigits: 2 });
  return `${text} ${currencySymbol(currency)}`;
}
