import api from './api';

export const authService = {
  async register(payload) {
    const { data } = await api.post('/auth/register', payload);
    return data;
  },
  async login(payload) {
    const { data } = await api.post('/auth/login', payload);
    return data;
  },
  async adminLogin(payload) {
    const { data } = await api.post('/auth/admin/login', payload);
    return data;
  },
  async getMe() {
    const { data } = await api.get('/auth/me');
    return data;
  },
  async getHealth() {
    const { data } = await api.get('/health');
    return data;
  },
};
