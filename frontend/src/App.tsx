import React, { useState } from 'react';
import { AuthProvider, useAuth } from './contexts/AuthContext';
import { BookingProvider } from './contexts/BookingContext';

// Import RBAC types from centralized types file
import { UserRole } from './types/rbac-types';
import type { Permission, AuthUser, RouteConfig } from './types/rbac-types';

// Import RBAC Components
import UnifiedLogin from './components/auth/UnifiedLogin';
import RBACRouter from './components/rbac/RBACRouter';
import PermissionGuard from './components/rbac/PermissionGuard';

// Import Dashboard Components
import AdminDashboard from './pages/AdminDashboard';
import UserDashboard from './pages/UserDashboard';
import BouncerDashboard from './pages/BouncerDashboard';

// Legacy Pages (for backward compatibility)
import RegistrationPage from './pages/RegistrationPage';
import LoginSelection from './pages/LoginSelection';

type PageType = 'login' | 'register' | 'dashboard' | 'legacy-selection';

const AppContent: React.FC = () => {
  const { currentUser, isAuthenticated, logout, hasRole } = useAuth();
  const [currentPage, setCurrentPage] = useState<PageType>('login');

  // Redirect to dashboard if user is already authenticated
  React.useEffect(() => {
    if (isAuthenticated && currentUser) {
      setCurrentPage('dashboard');
    } else if (!isAuthenticated) {
      setCurrentPage('login');
    }
  }, [isAuthenticated, currentUser]);

  const handleLoginSuccess = () => {
    setCurrentPage('dashboard');
  };

  const handleRegisterClick = () => {
    setCurrentPage('register');
  };

  const handleLogout = () => {
    logout();
    setCurrentPage('login');
  };

  const handleLegacySelection = () => {
    setCurrentPage('legacy-selection');
  };

  const renderPage = () => {
    switch (currentPage) {
      case 'login':
        return (
          <UnifiedLogin
            onLoginSuccess={handleLoginSuccess}
            onRegisterClick={handleRegisterClick}
          />
        );

      case 'register':
        return (
          <RegistrationPage
            onRegistrationSuccess={() => setCurrentPage('login')}
          />
        );

      case 'dashboard':
        if (!isAuthenticated || !currentUser) {
          return <div>Redirecting to login...</div>;
        }

        // Use RBAC router for role-based dashboard rendering
        return <RBACRouter />;

      case 'legacy-selection':
        return (
          <LoginSelection
            onSelectUserType={() => setCurrentPage('login')}
            onRegisterClick={handleRegisterClick}
          />
        );

      default:
        return <UnifiedLogin onLoginSuccess={handleLoginSuccess} />;
    }
  };

  // Navigation Overlay removed - no more top right corner icons
  const NavigationOverlay = () => null;

  return (
    <div className="relative">
      {renderPage()}
      <NavigationOverlay />
    </div>
  );
};

const App: React.FC = () => {
  return (
    <AuthProvider>
      <BookingProvider>
        <AppContent />
      </BookingProvider>
    </AuthProvider>
  );
};

export default App;