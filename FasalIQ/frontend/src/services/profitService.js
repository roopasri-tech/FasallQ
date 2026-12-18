import api from './api';

export const profitService = {
  async calculate(payload) {
    const { data } = await api.post('/profit/calculate', payload);
    return data;
  },
  async getHistory() {
    const { data } = await api.get('/profit/history');
    return data;
  },
  async remove(id) {
    await api.delete(`/profit/history/${id}`);
  },
  async compare(landAreaAcres = 1) {
    const { data } = await api.get('/profit/compare', {
      params: { land_area_acres: landAreaAcres },
    });
    return data;
  },
};
