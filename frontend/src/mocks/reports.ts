export interface CategoryExpense {
  category: string;
  amount: number;
}

export interface MonthlyExpense {
  month: string; // русская подпись, например «янв.», «февр.»
  amount: number;
}

// Data for the Pie Chart (by category)
export const mockCategoryData: CategoryExpense[] = [
  { category: 'Развлечения', amount: 150.00 },
  { category: 'Работа', amount: 100.00 },
  { category: 'Коммунальные', amount: 80.50 },
  { category: 'Без категории', amount: 25.00 },
];

// Data for the Bar/Line Chart (by month)
export const mockMonthlyData: MonthlyExpense[] = [
  { month: 'авг.', amount: 120 },
  { month: 'сен.', amount: 150 },
  { month: 'окт.', amount: 130 },
  { month: 'ноя.', amount: 180 },
  { month: 'дек.', amount: 250 },
];