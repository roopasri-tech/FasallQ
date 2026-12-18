import api from './api';

export const adminService = {
  async getOverview() {
    const { data } = await api.get('/admin/overview');
    return data;
  },
  async getAuditLogs(limit = 50) {
    const { data } = await api.get('/admin/audit-logs', { params: { limit } });
    return data;
  },
  async listDatasets() {
    const { data } = await api.get('/datasets');
    return data;
  },
  async uploadDataset(file, datasetType, sourceLabel = 'ADMIN_UPLOAD_CSV') {
    const formData = new FormData();
    formData.append('file', file);
    formData.append('dataset_type', datasetType);
    formData.append('source_label', sourceLabel);
    const { data } = await api.post('/datasets/upload', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    });
    return data;
  },
};
