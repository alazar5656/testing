export interface User {
  id: number;
  username: string;
  email: string;
  role: string;
}

export interface Product {
  id: number;
  name: string;
  description: string;
  category: string;
  price: number;
  cost: number;
  stock_quantity: number;
  min_stock_level: number;
  sku: string;
  barcode?: string;
  image_url?: string;
  supplier?: string;
  created_at: string;
  updated_at: string;
}

export interface Category {
  id: number;
  name: string;
  description?: string;
  created_at: string;
}

export interface Sale {
  id: number;
  total_amount: number;
  payment_method: string;
  customer_name?: string;
  customer_email?: string;
  items?: string;
  created_at: string;
}

export interface SaleItem {
  id: number;
  sale_id: number;
  product_id: number;
  quantity: number;
  unit_price: number;
}

export interface CreateSaleRequest {
  items: {
    product_id: number;
    quantity: number;
  }[];
  payment_method: string;
  customer_name?: string;
  customer_email?: string;
}

export interface DashboardStats {
  totalProducts: number;
  lowStockProducts: number;
  todaySales: number;
  todayRevenue: number;
  inventoryValue: number;
}

export interface AuthResponse {
  token: string;
  user: User;
}

export interface LoginRequest {
  username: string;
  password: string;
}

export interface RegisterRequest {
  username: string;
  email: string;
  password: string;
}