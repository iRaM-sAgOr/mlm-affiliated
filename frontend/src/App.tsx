import React from 'react';
import { Routes, Route, useParams } from 'react-router-dom';
import { Typography } from '@mui/material';
import { Box } from '@mui/material';
import Navbar from './components/Navbar';
import HomePage from './pages/HomePage';
import LoginPage from './pages/LoginPage';
import RegisterPage from './pages/RegisterPage';
import DashboardPage from './pages/DashboardPage';
import ProductsPage from './pages/ProductsPage';
import TeamPage from './pages/TeamPage';
import CommissionsPage from './pages/CommissionsPage';
import PayoutsPage from './pages/PayoutsPage';
import ProfilePage from './pages/ProfilePage';
import AdminPage from './pages/AdminPage';
import { AuthProvider } from './hooks/useAuth';
import ProtectedRoute from './components/ProtectedRoute';
import { NotificationProvider } from './contexts/NotificationContext';
import { LoadingProvider } from './contexts/LoadingContext';

function App() {
  return (
    <NotificationProvider>
      <LoadingProvider>
        <AuthProvider>
          <Box sx={{ flexGrow: 1 }}>
            <Navbar />
            <Box sx={{ p: 2 }}>
              <Routes>
                <Route path="/" element={<HomePage />} />
                <Route path="/login" element={<LoginPage />} />
                <Route path="/register" element={<RegisterPage />} />
                <Route path="/r/:linkCode" element={<AffiliateRedirect />} />

                <Route
                  path="/dashboard"
                  element={
                    <ProtectedRoute>
                      <DashboardPage />
                    </ProtectedRoute>
                  }
                />

                <Route
                  path="/products"
                  element={
                    <ProtectedRoute>
                      <ProductsPage />
                    </ProtectedRoute>
                  }
                />

                <Route
                  path="/team"
                  element={
                    <ProtectedRoute>
                      <TeamPage />
                    </ProtectedRoute>
                  }
                />

                <Route
                  path="/commissions"
                  element={
                    <ProtectedRoute>
                      <CommissionsPage />
                    </ProtectedRoute>
                  }
                />

                <Route
                  path="/payouts"
                  element={
                    <ProtectedRoute>
                      <PayoutsPage />
                    </ProtectedRoute>
                  }
                />

                <Route
                  path="/profile"
                  element={
                    <ProtectedRoute>
                      <ProfilePage />
                    </ProtectedRoute>
                  }
                />

                <Route
                  path="/admin/*"
                  element={
                    <ProtectedRoute adminOnly>
                      <AdminPage />
                    </ProtectedRoute>
                  }
                />
              </Routes>
            </Box>
          </Box>
        </AuthProvider>
      </LoadingProvider>
    </NotificationProvider>
  );
}

// Affiliate link redirect component
const AffiliateRedirect: React.FC = () => {
  const { linkCode } = useParams();

  return (
    <Box sx={{ textAlign: 'center', mt: 4 }}>
      <Typography variant="h4">Redirecting...</Typography>
      <Typography>Affiliate link: {linkCode}</Typography>
    </Box>
  );
};

export default App;