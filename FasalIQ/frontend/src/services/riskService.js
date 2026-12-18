import api from './api';

export const riskService = {
  async getAnalysis() {
    const { data } = await api.get('/risk/analysis');
    return data;
  },
  async getCropRisk(cropId) {
    const { data } = await api.get(`/risk/analysis/${cropId}`);
    return data;
  },
};
