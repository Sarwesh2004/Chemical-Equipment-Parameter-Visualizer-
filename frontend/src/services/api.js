import axios from 'axios';

const API_BASE_URL = 'http://127.0.0.1:8000/api';

const api = axios.create({
    baseURL: API_BASE_URL,
    headers: {
        'Content-Type': 'application/json',
    },
});

// Add auth token to requests if available
api.interceptors.request.use((config) => {
    const token = localStorage.getItem('authToken');
    if (token) {
        config.headers.Authorization = `Token ${token}`;
    }
    return config;
});

// Auth API
export const authAPI = {
    login: (username, password) =>
        api.post('/auth/login/', { username, password }),

    register: (username, email, password) =>
        api.post('/auth/register/', { username, email, password }),

    logout: () => api.post('/auth/logout/'),
};

// Upload API
export const uploadAPI = {
    uploadCSV: (file) => {
        const formData = new FormData();
        formData.append('file', file);
        return api.post('/upload/', formData, {
            headers: { 'Content-Type': 'multipart/form-data' },
        });
    },
};

// Data API
export const dataAPI = {
    getEquipment: (uploadId = null) => {
        const params = uploadId ? { upload_id: uploadId } : {};
        return api.get('/equipment/', { params });
    },

    getSummary: (uploadId = null) => {
        const url = uploadId ? `/summary/${uploadId}/` : '/summary/';
        return api.get(url);
    },

    getHistory: () => api.get('/history/'),

    getHistoryDetail: (id) => api.get(`/history/${id}/`),
};

// Report API
export const reportAPI = {
    downloadPDF: async (uploadId = null) => {
        const url = uploadId ? `/report/pdf/${uploadId}/` : '/report/pdf/';
        const response = await api.get(url, { responseType: 'blob' });

        // Create download link
        const blob = new Blob([response.data], { type: 'application/pdf' });
        const downloadUrl = window.URL.createObjectURL(blob);
        const link = document.createElement('a');
        link.href = downloadUrl;
        link.download = `equipment_report_${uploadId || 'latest'}.pdf`;
        document.body.appendChild(link);
        link.click();
        link.remove();
        window.URL.revokeObjectURL(downloadUrl);
    },
};

export default api;
