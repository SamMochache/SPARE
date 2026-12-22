import type { Branch } from '../types/shop';

// Tax and discount policy defaults; configure these to match the business and applicable law.
export const VAT_RATE = 0.16;
export const MAX_DISCOUNT_PERCENT = 20;

// Business identity is intentionally blank until configured by the business owner.
export const shopProfile = {
  name: '',
  legalName: '',
  address: '',
  phone: '',
  email: '',
  kraPin: ''
};

// Branches and signed-in user details must come from the authenticated API.
export const branches: Branch[] = [];
