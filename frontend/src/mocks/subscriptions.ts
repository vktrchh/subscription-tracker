import { Subscription, Category } from '../api/types';

export const mockCategories: Category[] = [
  { id: '1', name: 'Entertainment' },
  { id: '2', name: 'Work' },
];

export const mockSubscriptions: Subscription[] = [
  {
    id: '1',
    name: 'Netflix',
    cost: '15.99',
    currency: 'USD',
    periodicity: 'MONTH',
    status: 'ACTIVE',
    next_charge_date: '2026-12-15T00:00:00Z',
    category_id: '1',
  },
  {
    id: '2',
    name: 'Spotify',
    cost: '9.99',
    currency: 'USD',
    periodicity: 'MONTH',
    status: 'PAUSED',
    next_charge_date: '2026-12-20T00:00:00Z',
    category_id: '1',
  },
  {
    id: '3',
    name: 'GitHub Copilot',
    cost: '100.00',
    currency: 'USD',
    periodicity: 'YEAR',
    status: 'ACTIVE',
    next_charge_date: '2027-01-10T00:00:00Z',
    category_id: '2',
  },
];