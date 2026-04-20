import React, { createContext, useState, useEffect, useCallback } from 'react';
import { getWebSocketURL, WS_ENDPOINTS, healthCheck } from '../services/api';

const AppContext = createContext();

export const AppProvider = ({ children }) => {
  const [appState, setAppState] = useState({
    // Connection states
    apiConnected: false,
    wsConnected: false,

    // Crowd data
    crowdPulse: { pulse_score: 0, zones: {}, timestamp: null },
    heatmap: { hotspots: [], density_map: {}, timestamp: null },
    alerts: [],

    // User data
    user: null,
    userLocation: null,
    userRewards: 0,

    // Event data
    currentEvent: null,

    // Notifications
    notifications: [],

    // UI state
    demoMode: false,
    accessibilityMode: false,
  });

  // WebSocket connections
  const [sockets, setSockets] = useState({
    crowdPulse: null,
    heatmap: null,
    alerts: null,
    personal: null,
  });

  // Initialize API health check
  useEffect(() => {
    const checkAPI = async () => {
      try {
        await healthCheck();
        setAppState((prev) => ({ ...prev, apiConnected: true }));
      } catch (error) {
        console.error('API health check failed:', error);
        setAppState((prev) => ({ ...prev, apiConnected: false }));
      }
    };

    checkAPI();
    const interval = setInterval(checkAPI, 30000); // Check every 30s
    return () => clearInterval(interval);
  }, []);

  // Connect to crowd pulse WebSocket
  const connectCrowdPulse = useCallback(function connectCrowdPulse() {
    if (sockets.crowdPulse) return;

    const ws = new WebSocket(getWebSocketURL(WS_ENDPOINTS.CROWD_PULSE));

    ws.onopen = () => {
      console.log('✅ Connected to Crowd Pulse');
      setSockets((prev) => ({ ...prev, crowdPulse: ws }));
    };

    ws.onmessage = (event) => {
      const message = JSON.parse(event.data);
      setAppState((prev) => ({
        ...prev,
        crowdPulse: message.data || message,
        wsConnected: true,
      }));
    };

    ws.onerror = (error) => {
      console.error('Crowd Pulse WS Error:', error);
    };

    ws.onclose = () => {
      console.log('Crowd Pulse disconnected, reconnecting...');
      setSockets((prev) => ({ ...prev, crowdPulse: null }));
      setTimeout(connectCrowdPulse, 3000); // Reconnect after 3s
    };
  }, [sockets.crowdPulse]);

  // Connect to heatmap WebSocket
  const connectHeatmap = useCallback(function connectHeatmap() {
    if (sockets.heatmap) return;

    const ws = new WebSocket(getWebSocketURL(WS_ENDPOINTS.HEATMAP));

    ws.onopen = () => {
      console.log('✅ Connected to Heatmap');
      setSockets((prev) => ({ ...prev, heatmap: ws }));
    };

    ws.onmessage = (event) => {
      const message = JSON.parse(event.data);
      setAppState((prev) => ({
        ...prev,
        heatmap: message.data || message,
      }));
    };

    ws.onerror = (error) => {
      console.error('Heatmap WS Error:', error);
    };

    ws.onclose = () => {
      console.log('Heatmap disconnected, reconnecting...');
      setSockets((prev) => ({ ...prev, heatmap: null }));
      setTimeout(connectHeatmap, 3000);
    };
  }, [sockets.heatmap]);

  // Connect to alerts WebSocket
  const connectAlerts = useCallback(function connectAlerts() {
    if (sockets.alerts) return;

    const ws = new WebSocket(getWebSocketURL(WS_ENDPOINTS.ALERTS));

    ws.onopen = () => {
      console.log('✅ Connected to Alerts');
      setSockets((prev) => ({ ...prev, alerts: ws }));
    };

    ws.onmessage = (event) => {
      const message = JSON.parse(event.data);
      const alertData = message.data || message;

      setAppState((prev) => ({
        ...prev,
        alerts: Array.isArray(alertData)
          ? alertData
          : [alertData, ...(prev.alerts || [])].slice(0, 20), // Keep last 20
      }));

      // Add notification
      addNotification({
        type: 'alert',
        severity: alertData.severity,
        message: alertData.message,
        timestamp: new Date(),
      });
    };

    ws.onerror = (error) => {
      console.error('Alerts WS Error:', error);
    };

    ws.onclose = () => {
      console.log('Alerts disconnected, reconnecting...');
      setSockets((prev) => ({ ...prev, alerts: null }));
      setTimeout(connectAlerts, 3000);
    };
  }, [sockets.alerts, addNotification]);

  // Connect to personal recommendations WebSocket
  const connectPersonal = useCallback(function connectPersonal(userId) {
    if (!userId || sockets.personal) return;

    const ws = new WebSocket(
      getWebSocketURL(WS_ENDPOINTS.PERSONAL(userId))
    );

    ws.onopen = () => {
      console.log('✅ Connected to Personal Recommendations');
      setSockets((prev) => ({ ...prev, personal: ws }));
    };

    ws.onmessage = (event) => {
      const message = JSON.parse(event.data);
      const recommendation = message.data || message;

      addNotification({
        type: 'recommendation',
        message: recommendation.message,
        data: recommendation,
        timestamp: new Date(),
      });
    };

    ws.onerror = (error) => {
      console.error('Personal WS Error:', error);
    };

    ws.onclose = () => {
      console.log('Personal recommendations disconnected');
      setSockets((prev) => ({ ...prev, personal: null }));
    };
  }, [sockets.personal]);

  // Add notification
  function addNotification(notification) {
    setAppState((prev) => ({
      ...prev,
      notifications: [
        notification,
        ...prev.notifications.slice(0, 9),
      ],
    }));
  }

  // Remove notification
  const removeNotification = useCallback((id) => {
    setAppState((prev) => ({
      ...prev,
      notifications: prev.notifications.filter((n, i) => i !== id),
    }));
  }, []);

  // Set user
  const setUser = useCallback((user) => {
    setAppState((prev) => ({
      ...prev,
      user,
    }));

    if (user?.id) {
      connectPersonal(user.id);
    }
  }, [connectPersonal]);

  // Update user location
  const updateLocation = useCallback((location) => {
    setAppState((prev) => ({
      ...prev,
      userLocation: location,
    }));
  }, []);

  // Update user rewards
  const updateRewards = useCallback((points) => {
    setAppState((prev) => ({
      ...prev,
      userRewards: prev.userRewards + points,
    }));
  }, []);

  // Set event
  const setEvent = useCallback((event) => {
    setAppState((prev) => ({
      ...prev,
      currentEvent: event,
    }));
  }, []);

  // Toggle demo mode
  const toggleDemoMode = useCallback(() => {
    setAppState((prev) => ({
      ...prev,
      demoMode: !prev.demoMode,
    }));
  }, []);

  // Toggle accessibility mode
  const toggleAccessibilityMode = useCallback(() => {
    setAppState((prev) => ({
      ...prev,
      accessibilityMode: !prev.accessibilityMode,
    }));
  }, []);

  // Connect all WebSockets on mount
  useEffect(() => {
    connectCrowdPulse();
    connectHeatmap();
    connectAlerts();

    return () => {
      Object.values(sockets).forEach((socket) => {
        if (socket) socket.close();
      });
    };
  }, []);

  const value = {
    // State
    state: appState,

    // WebSocket connections
    sockets,
    connectCrowdPulse,
    connectHeatmap,
    connectAlerts,
    connectPersonal,

    // Setters
    setUser,
    updateLocation,
    updateRewards,
    setEvent,
    addNotification,
    removeNotification,
    toggleDemoMode,
    toggleAccessibilityMode,
  };

  return (
    <AppContext.Provider value={value}>
      {children}
    </AppContext.Provider>
  );
};
