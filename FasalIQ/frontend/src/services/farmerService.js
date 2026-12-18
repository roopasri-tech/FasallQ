import api from './api';

export const farmerService = {
  async getProfile() {
    const { data } = await api.get('/farmers/profile');
    return data;
  },
  async updateProfile(payload) {
    const { data } = await api.put('/farmers/profile', payload);
    return data;
  },
  async getDashboardStats() {
    const { data } = await api.get('/farmers/dashboard-stats');
    return data;
  },
  async listFarms() {
    const { data } = await api.get('/farmers/farms');
    return data;
  },
  async createFarm(payload) {
    const { data } = await api.post('/farmers/farms', payload);
    return data;
  },
  async updateFarm(id, payload) {
    const { data } = await api.put(`/farmers/farms/${id}`, payload);
    return data;
  },
  async deleteFarm(id) {
    await api.delete(`/farmers/farms/${id}`);
  },
};
