import api from './api';

export const recommendationService = {
  async getModelInfo() {
    const { data } = await api.get('/recommendations/model-info');
    return data;
  },
  async generate(payload) {
    const { data } = await api.post('/recommendations', payload);
    return data;
  },
  async getHistory() {
    const { data } = await api.get('/recommendations/history');
    return data;
  },
  async getById(id) {
    const { data } = await api.get(`/recommendations/${id}`);
    return data;
  },
  async remove(id) {
    await api.delete(`/recommendations/${id}`);
  },
};
