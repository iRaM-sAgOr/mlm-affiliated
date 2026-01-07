import axios, { AxiosError } from 'axios';

const API_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000/api/v1';

const api = axios.create({
  baseURL: API_URL,
});

// Store to bypass circular dependency
let notificationCallback: ((message: string, type: 'error' | 'success' | 'info' | 'warning') => void) | null = null;

export const setNotificationCallback = (
  callback: (message: string, type: 'error' | 'success' | 'info' | 'warning') => void
) => {
  notificationCallback = callback;
};

api.interceptors.request.use((config) => {
  const token = localStorage.getItem('token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

api.interceptors.response.use(
  (response) => response,
  (error: AxiosError) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('token');
      notificationCallback?.('Session expired. Please login again.', 'error');
      window.location.href = '/login';
    } else if (error.response?.status === 403) {
      notificationCallback?.('You do not have permission to perform this action.', 'error');
    } else if (error.response?.status === 400) {
      const message = (error.response?.data as Record<string, any>)?.detail || 'Invalid request';
      notificationCallback?.(message, 'error');
    } else if (error.response?.status && error.response.status >= 500) {
      notificationCallback?.('Server error. Please try again later.', 'error');
    } else if (!error.response) {
      notificationCallback?.('Network error. Please check your connection.', 'error');
    }
    return Promise.reject(error);
  }
);

export default api;
