import React from 'react';
import { useAuth } from '../../contexts/AuthContext';
import { Permission, UserRole } from '../../types/rbac-types';

interface PermissionGuardProps {
  children: React.ReactNode;
  permission?: Permission;
  role?: UserRole;
  permissions?: Permission[];
  roles?: UserRole[];
  fallback?: React.ReactNode;
  requireAll?: boolean; // If true, require all permissions/roles; if false, require any
}

const PermissionGuard: React.FC<PermissionGuardProps> = ({
  children,
  permission,
  role,
  permissions = [],
  roles = [],
  fallback = null,
  requireAll = true
}) => {
  const { hasPermission, hasRole, currentUser } = useAuth();

  // If user is not authenticated, don't render anything
  if (!currentUser) {
    return <>{fallback}</>;
  }

  // Check role-based access
  if (role && !hasRole(role)) {
    return <>{fallback}</>;
  }

  if (roles.length > 0) {
    const hasRequiredRole = requireAll
      ? roles.every(r => hasRole(r))
      : roles.some(r => hasRole(r));

    if (!hasRequiredRole) {
      return <>{fallback}</>;
    }
  }

  // Check permission-based access
  if (permission && !hasPermission(permission)) {
    return <>{fallback}</>;
  }

  if (permissions.length > 0) {
    const hasRequiredPermission = requireAll
      ? permissions.every(p => hasPermission(p))
      : permissions.some(p => hasPermission(p));

    if (!hasRequiredPermission) {
      return <>{fallback}</>;
    }
  }

  // User has all required permissions/roles
  return <>{children}</>;
};

export default PermissionGuard;