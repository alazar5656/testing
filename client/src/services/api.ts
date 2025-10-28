import axios from 'axios';
import { AuthResponse, LoginRequest, RegisterRequest, Product, Category, Sale, CreateSaleRequest, DashboardStats } from '../types';

const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:5000/api';

const api = axios.create({
  baseURL: API_BASE_URL,
});

// Add auth token to requests
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

// Handle auth errors
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('token');
      localStorage.removeItem('user');
      window.location.href = '/login';
    }
    return Promise.reject(error);
  }
);

// Auth API
export const authAPI = {
  login: (credentials: LoginRequest): Promise<AuthResponse> =>
    api.post('/auth/login', credentials).then(res => res.data),
  
  register: (userData: RegisterRequest): Promise<AuthResponse> =>
    api.post('/auth/register', userData).then(res => res.data),
};

// Products API
export const productsAPI = {
  getAll: (params?: { category?: string; search?: string; low_stock?: boolean }): Promise<Product[]> =>
    api.get('/products', { params }).then(res => res.data),
  
  getById: (id: number): Promise<Product> =>
    api.get(`/products/${id}`).then(res => res.data),
  
  create: (productData: FormData): Promise<{ id: number; message: string }> =>
    api.post('/products', productData, {
      headers: { 'Content-Type': 'multipart/form-data' }
    }).then(res => res.data),
  
  update: (id: number, productData: FormData): Promise<{ message: string }> =>
    api.put(`/products/${id}`, productData, {
      headers: { 'Content-Type': 'multipart/form-data' }
    }).then(res => res.data),
  
  delete: (id: number): Promise<{ message: string }> =>
    api.delete(`/products/${id}`).then(res => res.data),
};

// Categories API
export const categoriesAPI = {
  getAll: (): Promise<Category[]> =>
    api.get('/categories').then(res => res.data),
  
  create: (categoryData: { name: string; description?: string }): Promise<{ id: number; message: string }> =>
    api.post('/categories', categoryData).then(res => res.data),
};

// Sales API
export const salesAPI = {
  getAll: (params?: { start_date?: string; end_date?: string }): Promise<Sale[]> =>
    api.get('/sales', { params }).then(res => res.data),
  
  create: (saleData: CreateSaleRequest): Promise<{ id: number; total_amount: number; message: string }> =>
    api.post('/sales', saleData).then(res => res.data),
};

// Dashboard API
export const dashboardAPI = {
  getStats: (): Promise<DashboardStats> =>
    api.get('/dashboard/stats').then(res => res.data),
};

export default api;