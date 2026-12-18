import api from './api';

export const cropService = {
  async list(params = {}) {
    const { data } = await api.get('/crops', { params });
    return data;
  },
  async get(id) {
    const { data } = await api.get(`/crops/${id}`);
    return data;
  },
  async create(payload) {
    const { data } = await api.post('/crops', payload);
    return data;
  },
  async update(id, payload) {
    const { data } = await api.put(`/crops/${id}`, payload);
    return data;
  },
  async remove(id) {
    await api.delete(`/crops/${id}`);
  },
};
