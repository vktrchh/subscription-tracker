export type SubscriptionStatus = 'ACTIVE' | 'PAUSED' | 'CANCELLED';
export type Periodicity = 'WEEK' | 'MONTH' | 'QUARTER' | 'YEAR' | 'CUSTOM';

export interface Category {
  id: string;
  name: string;
}

export interface Subscription {
  id: string;
  name: string;
  cost: string; // String based on HLD! Money is a string "10.99"
  currency: string;
  periodicity: Periodicity;
  status: SubscriptionStatus;
  next_charge_date: string; // ISO 8601 format
  category_id: string | null;
}