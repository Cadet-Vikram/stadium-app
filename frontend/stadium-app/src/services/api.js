import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

const api = axios.create({
  baseURL: API_BASE_URL,
  timeout: 10000,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Response interceptor for error handling
api.interceptors.response.use(
  (response) => response,
  (error) => {
    console.error('API Error:', error.response?.data || error.message);
    return Promise.reject(error);
  }
);

// Crowd Management APIs
export const crowdAPI = {
  // Get current crowd status
  getCrowdStatus: () =>
    api.get('/api/crowd/status').then((res) => res.data),

  // Get crowd analytics
  getCrowdAnalytics: (zone_id = null) => {
    const params = zone_id ? { zone_id } : {};
    return api.get('/api/crowd/analytics', { params }).then((res) => res.data);
  },

  // Get crowd prediction
  getPrediction: (zone_id, day_of_week = 0, is_event_day = false) =>
    api.post('/api/crowd/predict', {
      zone_id,
      day_of_week,
      is_event_day,
    }).then((res) => res.data),

  // Get exit recommendations
  getExitRecommendations: (crowd_density) =>
    api.post('/api/crowd/exit-strategy', {
      crowd_density,
    }).then((res) => res.data),

  // Voice AI query
  getVoiceAIResponse: (user_id, query) =>
    api.post('/api/crowd/voice-ai', {
      user_id,
      query,
    }).then((res) => res.data),

  // Report emergency
  reportEmergency: (zone_id, emergency_type, description) =>
    api.post('/api/crowd/emergency', {
      zone_id,
      emergency_type,
      description,
    }).then((res) => res.data),

  // Get emergency alerts
  getEmergencyAlerts: () =>
    api.get('/api/crowd/alerts').then((res) => res.data),
};

// User APIs
export const userAPI = {
  // Get user profile
  getUserProfile: (user_id) =>
    api.get(`/api/users/${user_id}`).then((res) => res.data),

  // Update user profile
  updateUserProfile: (user_id, data) =>
    api.put(`/api/users/${user_id}`, data).then((res) => res.data),

  // Get user location
  getUserLocation: (user_id) =>
    api.get(`/api/users/${user_id}/location`).then((res) => res.data),

  // Update user location
  updateUserLocation: (user_id, latitude, longitude, zone_id) =>
    api.post(`/api/users/${user_id}/location`, {
      latitude,
      longitude,
      zone_id,
    }).then((res) => res.data),

  // Get user reward points
  getUserRewards: (user_id) =>
    api.get(`/api/users/${user_id}/rewards`).then((res) => res.data),

  // Add reward points
  addRewardPoints: (user_id, points, reason) =>
    api.post(`/api/users/${user_id}/rewards`, {
      points,
      reason,
    }).then((res) => res.data),
};

// Event APIs
export const eventAPI = {
  // Get current event
  getCurrentEvent: () =>
    api.get('/api/events/current').then((res) => res.data),

  // Get event details
  getEventDetails: (event_id) =>
    api.get(`/api/events/${event_id}`).then((res) => res.data),

  // Get all events
  getEvents: () =>
    api.get('/api/events').then((res) => res.data),
};

// WebSocket URLs
export const getWebSocketURL = (endpoint) => {
  const wsProtocol = API_BASE_URL.startsWith('https') ? 'wss' : 'ws';
  const baseURL = API_BASE_URL.replace(/^https?:\/\//, '').replace(/\/$/, '');
  return `${wsProtocol}://${baseURL}${endpoint}`;
};

export const WS_ENDPOINTS = {
  CROWD_PULSE: '/ws/crowd-pulse',
  HEATMAP: '/ws/heatmap',
  ALERTS: '/ws/alerts',
  PERSONAL: (userId) => `/ws/personal/${userId}`,
};

// Health check
export const healthCheck = () =>
  api.get('/health').then((res) => res.data);

export default api;
