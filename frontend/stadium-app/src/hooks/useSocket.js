import { useState, useEffect } from 'react';

export const useSocket = (url) => {
  const [data, setData] = useState(null);
  const [connected, setConnected] = useState(false);

  useEffect(() => {
    const socket = new WebSocket(url);

    socket.onopen = () => {
      console.log('WebSocket Connected');
      setConnected(true);
    };

    socket.onmessage = (event) => {
      try {
        const message = JSON.parse(event.data);
        setData(message.data ?? message);
      } catch (error) {
        console.error('WebSocket message parse failed:', error);
      }
    };

    socket.onclose = () => {
      console.log('WebSocket Disconnected');
      setConnected(false);
    };

    return () => {
      socket.close();
    };
  }, [url]);

  return { data, connected };
};
