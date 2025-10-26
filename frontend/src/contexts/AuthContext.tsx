import React, { createContext, useContext, useState, useEffect } from 'react';
import axios from 'axios';

// Import RBAC types from centralized types file
import { UserRole, Permission, ROLE_PERMISSIONS } from '../types/rbac-types';
import type { AuthUser, RouteConfig, RolePermissions } from '../types/rbac-types';

export interface RBACContextType {
  currentUser: AuthUser | null;
  token: string | null;
  login: (email: string, password: string) => Promise<boolean>;
  logout: () => void;
  register: (userData: any) => Promise<boolean>;
  isAuthenticated: boolean;
  hasPermission: (permission: Permission) => boolean;
  hasRole: (role: UserRole) => boolean;
  canAccessRoute: (routeConfig: RouteConfig) => boolean;
}

export interface RegisteredUser {
  id: string;
  firstName: string;
  lastName: string;
  email: string;
  password: string;
  userType: UserRole;
  registeredAt: string;
}

export interface TokenResponse {
  access_token: string;
  refresh_token: string;
  token_type: string;
  expires_in: number;
  user: {
    id: string;
    email: string;
    first_name: string;
    last_name: string;
    phone?: string;
    role: string;
    is_active: boolean;
    is_verified: boolean;
    created_at: string;
  };
}

// Configure axios defaults
const API_BASE_URL = 'http://localhost:8001/api';
axios.defaults.baseURL = API_BASE_URL;

const AuthContext = createContext<RBACContextType | undefined>(undefined);

export const useAuth = (): RBACContextType => {
  const context = useContext(AuthContext);
  if (context === undefined) {
    throw new Error('useAuth must be used within an AuthProvider');
  }
  return context;
};

export const AuthProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [currentUser, setCurrentUser] = useState<AuthUser | null>(null);
  const [token, setToken] = useState<string | null>(null);

  // Helper function to get user permissions based on role
  const getUserPermissions = (userRole: UserRole): Permission[] => {
    return ROLE_PERMISSIONS[userRole] || [];
  };

  // Helper function to create auth user object
  const createAuthUser = (tokenData: TokenResponse): AuthUser => {
    const userRole = tokenData.user.role.toLowerCase() as UserRole;
    const permissions = getUserPermissions(userRole);

    return {
      id: tokenData.user.id,
      firstName: tokenData.user.first_name,
      lastName: tokenData.user.last_name,
      email: tokenData.user.email,
      userType: userRole,
      role: tokenData.user.role,
      isActive: tokenData.user.is_active,
      isVerified: tokenData.user.is_verified,
      permissions
    };
  };

  // Load token and user from localStorage on app start
  useEffect(() => {
    const storedToken = localStorage.getItem('bouncer_access_token');
    const storedUser = localStorage.getItem('bouncer_current_user');

    if (storedToken && storedUser) {
      try {
        const parsedUser = JSON.parse(storedUser);
        setToken(storedToken);
        setCurrentUser(parsedUser);

        // Set axios default authorization header
        axios.defaults.headers.common['Authorization'] = `Bearer ${storedToken}`;
      } catch (error) {
        console.error('Error loading stored auth data:', error);
        localStorage.removeItem('bouncer_access_token');
        localStorage.removeItem('bouncer_refresh_token');
        localStorage.removeItem('bouncer_current_user');
      }
    }
  }, []);

  const register = async (userData: Omit<RegisteredUser, 'id' | 'registeredAt'>): Promise<boolean> => {
    try {
      const response = await axios.post('/auth/register', {
        email: userData.email,
        password: userData.password,
        first_name: userData.firstName,
        last_name: userData.lastName,
        phone: userData.phone || ''
      });

      if (response.status === 200) {
        return true;
      }
      return false;
    } catch (error) {
      console.error('Registration error:', error);
      return false;
    }
  };

  const login = async (email: string, password: string): Promise<boolean> => {
    try {
      // Create form data for OAuth2PasswordRequestForm
      const formData = new FormData();
      formData.append('username', email); // FastAPI OAuth2 uses 'username' field
      formData.append('password', password);

      const response = await axios.post('/auth/login', formData, {
        headers: {
          'Content-Type': 'application/x-www-form-urlencoded',
        },
      });

      if (response.status === 200) {
        const tokenData: TokenResponse = response.data;
        const authUser = createAuthUser(tokenData);

        // Store tokens and user data
        setToken(tokenData.access_token);
        setCurrentUser(authUser);

        localStorage.setItem('bouncer_access_token', tokenData.access_token);
        localStorage.setItem('bouncer_refresh_token', tokenData.refresh_token);
        localStorage.setItem('bouncer_current_user', JSON.stringify(authUser));

        // Set axios default authorization header
        axios.defaults.headers.common['Authorization'] = `Bearer ${tokenData.access_token}`;

        return true;
      }
      return false;
    } catch (error: any) {
      console.error('Login error:', error);

      // Handle specific error messages from backend
      if (error.response?.status === 401) {
        throw new Error('Invalid email or password');
      } else if (error.response?.status === 403) {
        throw new Error('Account is not active or verified');
      }

      return false;
    }
  };

  const logout = () => {
    setCurrentUser(null);
    setToken(null);

    localStorage.removeItem('bouncer_access_token');
    localStorage.removeItem('bouncer_refresh_token');
    localStorage.removeItem('bouncer_current_user');

    // Remove axios default authorization header
    delete axios.defaults.headers.common['Authorization'];
  };

  // RBAC permission checking methods
  const hasPermission = (permission: Permission): boolean => {
    if (!currentUser) return false;

    // Admins have all permissions
    if (currentUser.userType === UserRole.ADMIN) {
      return true;
    }

    return currentUser.permissions.includes(permission);
  };

  const hasRole = (role: UserRole): boolean => {
    if (!currentUser) return false;
    return currentUser.userType === role;
  };

  const canAccessRoute = (routeConfig: RouteConfig): boolean => {
    if (!currentUser) return false;

    // Check if user has the required role
    if (!routeConfig.roles.includes(currentUser.userType)) {
      return false;
    }

    // Check if user has the required permissions (if specified)
    if (routeConfig.permissions) {
      return routeConfig.permissions.every(permission => hasPermission(permission));
    }

    return true;
  };

  const value: RBACContextType = {
    currentUser,
    token,
    login,
    logout,
    register,
    isAuthenticated: !!currentUser && !!token,
    hasPermission,
    hasRole,
    canAccessRoute
  };

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
};

// Legacy exports for backward compatibility
export type UserType = UserRole;
export { AuthUser, TokenResponse };