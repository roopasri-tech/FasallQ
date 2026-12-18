import api from './api';

export const marketService = {
  async listMarkets(state) {
    const { data } = await api.get('/markets', { params: state ? { state } : {} });
    return data;
  },
  async createMarket(payload) {
    const { data } = await api.post('/markets', payload);
    return data;
  },
  async getSummary(season) {
    const { data } = await api.get('/markets/summary', { params: season ? { season } : {} });
    return data;
  },
  async listPrices(params = {}) {
    const { data } = await api.get('/markets/prices', { params });
    return data;
  },
  async getTrends(cropId, marketId) {
    const { data } = await api.get(`/markets/trends/${cropId}`, {
      params: marketId ? { market_id: marketId } : {},
    });
    return data;
  },
  async getArrivals(cropId, marketId) {
    const { data } = await api.get(`/markets/arrivals/${cropId}`, {
      params: marketId ? { market_id: marketId } : {},
    });
    return data;
  },
  async addPrice(payload) {
    const { data } = await api.post('/markets/prices', payload);
    return data;
  },
  async deletePrice(priceId) {
    await api.delete(`/markets/prices/${priceId}`);
  },
  async addArrival(payload) {
    const { data } = await api.post('/markets/arrivals', payload);
    return data;
  },
};
