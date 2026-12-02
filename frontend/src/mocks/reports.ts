export interface CategoryExpense {
  category: string;
  amount: number;
}

export interface MonthlyExpense {
  month: string; // e.g., "Jan", "Feb"
  amount: number;
}

// Data for the Pie Chart (by category)
export const mockCategoryData: CategoryExpense[] = [
  { category: 'Entertainment', amount: 150.00 },
  { category: 'Work', amount: 100.00 },
  { category: 'Utilities', amount: 80.50 },
  { category: 'Uncategorized', amount: 25.00 },
];

// Data for the Bar/Line Chart (by month)
export const mockMonthlyData: MonthlyExpense[] = [
  { month: 'Aug', amount: 120 },
  { month: 'Sep', amount: 150 },
  { month: 'Oct', amount: 130 },
  { month: 'Nov', amount: 180 },
  { month: 'Dec', amount: 250 },
];