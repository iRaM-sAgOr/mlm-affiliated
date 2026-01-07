export interface User {
  id: number;
  email: string;
  full_name?: string;
  phone?: string;
  avatar_url?: string;
  bio?: string;
  role_id: number;
  is_active: boolean;
  is_superuser: boolean;
  is_verified: boolean;
  referral_code?: string;
  recruited_by_id?: number;
  total_selling_income: number;
  total_override_income: number;
  total_paid_out: number;
  created_at: string;
  updated_at?: string;
  last_login?: string;
}

export interface Product {
  id: number;
  name: string;
  description?: string;
  price: number;
  currency: string;
  image_url?: string;
  external_url: string;
  commission_percentage: number;
  direct_commission_percentage: number;
  owner_id: number;
  owner_name?: string;
  owner_email?: string;
  is_approved: boolean;
  is_active: boolean;
  total_sales: number;
  total_commission_paid: number;
  created_at: string;
  updated_at?: string;
  approved_at?: string;
}

export interface Sale {
  id: number;
  order_id: string;
  product_id: number;
  marketer_id: number;
  sale_amount: number;
  currency: string;
  direct_commission: number;
  override_commission_pool: number;
  platform_fee: number;
  status: string;
  affiliate_link?: string;
  buyer_email?: string;
  buyer_ip?: string;
  created_at: string;
  updated_at?: string;
  confirmed_at?: string;
  product_name?: string;
  marketer_name?: string;
}

export interface Commission {
  id: number;
  sale_id: number;
  product_id: number;
  marketer_id: number;
  commission_type: string;
  amount: number;
  currency: string;
  percentage: number;
  from_marketer_id?: number;
  level?: number;
  status: string;
  payout_id?: number;
  created_at: string;
  updated_at?: string;
  approved_at?: string;
  paid_at?: string;
  product_name?: string;
  marketer_name?: string;
  from_marketer_name?: string;
}

export interface Payout {
  id: number;
  user_id: number;
  payout_method: string;
  payout_reference?: string;
  total_amount: number;
  platform_fee: number;
  net_amount: number;
  currency: string;
  status: string;
  initiated_at: string;
  completed_at?: string;
  created_at: string;
  updated_at?: string;
  user_name?: string;
  user_email?: string;
}

export interface MLMNode {
  user_id: number;
  full_name?: string;
  email: string;
  avatar_url?: string;
  referral_code: string;
  level: number;
  total_selling_income: number;
  total_override_income: number;
  direct_recruits_count: number;
  team_size: number;
  created_at: string;
  children: MLMNode[];
}