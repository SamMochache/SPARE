export type RevenueRange = 'daily' | 'weekly' | 'monthly';

// Dashboard business metrics must come from reporting APIs, not hardcoded examples.
export const todaySummary = { sales: 0, comparisonSales: 0, comparisonLabel: '', transactions: 0, itemsSold: 0 };
export const hourlySales: { label: string; revenue: number }[] = [];
export const revenueSeries: Record<RevenueRange, { label: string; revenue: number; transactions: number }[]> = { daily: [], weekly: [], monthly: [] };
export const paymentBreakdown: { method: 'mpesa' | 'cash' | 'card' | 'bank'; label: string; amount: number; transactions: number }[] = [];
export const bestSellers: { name: string; sku: string; units: number; revenue: number }[] = [];
export const recentSales: never[] = [];
export const stockMovementSummary: { type: string; quantity: number; detail: string }[] = [];
