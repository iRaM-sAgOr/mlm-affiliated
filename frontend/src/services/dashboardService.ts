import api from './api';

export const dashboardService = {
  async getUserStats() {
    const response = await api.get('/users/me/stats');
    return response.data;
  },

  async getRecentCommissions() {
    const response = await api.get('/commissions', {
      params: { limit: 10 }
    });
    return response.data;
  },
};