import React from 'react';
import { useAuth } from '../../contexts/AuthContext';

// Import RBAC types from centralized types file
import { UserRole } from '../../types/rbac-types';
import type { RouteConfig } from '../../types/rbac-types';
import UserDashboard from '../../pages/UserDashboard';
import BouncerDashboard from '../../pages/BouncerDashboard';
import AdminDashboard from '../../pages/AdminDashboard';
import UnauthorizedPage from './UnauthorizedPage';
import LoadingPage from './LoadingPage';

// Route configurations with RBAC permissions
export const ROUTES: RouteConfig[] = [
  {
    path: '/dashboard',
    component: UserDashboard,
    roles: [UserRole.USER, UserRole.BOUNCER, UserRole.ADMIN],
    permissions: []
  },
  {
    path: '/admin',
    component: AdminDashboard,
    roles: [UserRole.ADMIN],
    permissions: []
  },
  {
    path: '/user',
    component: UserDashboard,
    roles: [UserRole.USER, UserRole.ADMIN],
    permissions: []
  },
  {
    path: '/bouncer',
    component: BouncerDashboard,
    roles: [UserRole.BOUNCER, UserRole.ADMIN],
    permissions: []
  }
];

interface RBACRouterProps {
  targetRoute?: string;
}

const RBACRouter: React.FC<RBACRouterProps> = ({ targetRoute }) => {
  const { currentUser, hasRole, hasPermission } = useAuth();

  // Show loading while checking authentication
  if (!currentUser) {
    return <LoadingPage message="Authenticating..." />;
  }

  // If no target route specified, redirect based on user role
  if (!targetRoute) {
    return <RoleBasedRedirect />;
  }

  // Find the route configuration
  const routeConfig = ROUTES.find(route => route.path === targetRoute);

  if (!routeConfig) {
    return <UnauthorizedPage message="Route not found" />;
  }

  // Check if user has the required role
  if (!routeConfig.roles.includes(currentUser.userType)) {
    return (
      <UnauthorizedPage
        message={`Access denied. Required role: ${routeConfig.roles.join(' or ')}`}
        userRole={currentUser.userType}
      />
    );
  }

  // Check if user has the required permissions
  if (routeConfig.permissions && routeConfig.permissions.length > 0) {
    const hasAllPermissions = routeConfig.permissions.every(permission =>
      hasPermission(permission)
    );

    if (!hasAllPermissions) {
      return (
        <UnauthorizedPage
          message="Access denied. Insufficient permissions"
          userRole={currentUser.userType}
        />
      );
    }
  }

  // User has access, render the component
  const Component = routeConfig.component;
  return <Component />;
};

// Component that redirects based on user role
const RoleBasedRedirect: React.FC = () => {
  const { currentUser } = useAuth();

  if (!currentUser) {
    return <LoadingPage message="Preparing your dashboard..." />;
  }

  // Redirect to appropriate dashboard based on role
  switch (currentUser.userType) {
    case UserRole.ADMIN:
      return <AdminDashboard />;
    case UserRole.USER:
      return <UserDashboard />;
    case UserRole.BOUNCER:
      return <BouncerDashboard />;
    default:
      return <UnauthorizedPage message="Invalid user role" />;
  }
};

export default RBACRouter;