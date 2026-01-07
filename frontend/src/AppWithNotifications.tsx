import React from 'react';
import App from './App';
import { setNotificationCallback } from './services/api';
import { useNotification } from './contexts/NotificationContext';

const AppWithNotifications: React.FC = () => {
  const { showNotification } = useNotification();

  React.useEffect(() => {
    setNotificationCallback(showNotification);
  }, [showNotification]);

  return <App />;
};

export default AppWithNotifications;
