export enum UserRole {
  ADMIN = 'admin',
  USER = 'user',
  BOUNCER = 'bouncer'
}

export enum Permission {
  // User permissions
  READ_OWN_BOOKINGS = 'read_own_bookings',
  CREATE_BOOKINGS = 'create_bookings',
  UPDATE_OWN_BOOKINGS = 'update_own_bookings',
  READ_PUBLIC_PROFILES = 'read_public_profiles',

  // Bouncer permissions
  READ_OWN_PROFILE = 'read_own_profile',
  UPDATE_OWN_PROFILE = 'update_own_profile',
  MANAGE_AVAILABILITY = 'manage_availability',
  READ_BOOKING_REQUESTS = 'read_booking_requests',
  RESPOND_TO_BOOKINGS = 'respond_to_bookings',
  READ_EARNINGS = 'read_earnings',

  // Admin permissions
  READ_ALL_USERS = 'read_all_users',
  CREATE_USERS = 'create_users',
  UPDATE_USERS = 'update_users',
  DELETE_USERS = 'delete_users',
  READ_ALL_BOOKINGS = 'read_all_bookings',
  UPDATE_ALL_BOOKINGS = 'update_all_bookings',
  READ_SYSTEM_METRICS = 'read_system_metrics',
  MANAGE_SYSTEM_CONFIG = 'manage_system_config',
  READ_FINANCIAL_REPORTS = 'read_financial_reports'
}

export interface RolePermissions {
  [UserRole.ADMIN]: Permission[];
  [UserRole.USER]: Permission[];
  [UserRole.BOUNCER]: Permission[];
}

export const ROLE_PERMISSIONS: RolePermissions = {
  [UserRole.ADMIN]: [
    Permission.READ_ALL_USERS,
    Permission.CREATE_USERS,
    Permission.UPDATE_USERS,
    Permission.DELETE_USERS,
    Permission.READ_ALL_BOOKINGS,
    Permission.UPDATE_ALL_BOOKINGS,
    Permission.READ_SYSTEM_METRICS,
    Permission.MANAGE_SYSTEM_CONFIG,
    Permission.READ_FINANCIAL_REPORTS,
    // Admin inherits all other permissions
    Permission.READ_OWN_BOOKINGS,
    Permission.CREATE_BOOKINGS,
    Permission.UPDATE_OWN_BOOKINGS,
    Permission.READ_PUBLIC_PROFILES,
    Permission.READ_OWN_PROFILE,
    Permission.UPDATE_OWN_PROFILE,
    Permission.MANAGE_AVAILABILITY,
    Permission.READ_BOOKING_REQUESTS,
    Permission.RESPOND_TO_BOOKINGS,
    Permission.READ_EARNINGS
  ],

  [UserRole.USER]: [
    Permission.READ_OWN_BOOKINGS,
    Permission.CREATE_BOOKINGS,
    Permission.UPDATE_OWN_BOOKINGS,
    Permission.READ_PUBLIC_PROFILES
  ],

  [UserRole.BOUNCER]: [
    Permission.READ_OWN_PROFILE,
    Permission.UPDATE_OWN_PROFILE,
    Permission.MANAGE_AVAILABILITY,
    Permission.READ_BOOKING_REQUESTS,
    Permission.RESPOND_TO_BOOKINGS,
    Permission.READ_EARNINGS,
    // Bouncers can also read their own bookings
    Permission.READ_OWN_BOOKINGS,
    Permission.UPDATE_OWN_BOOKINGS,
    Permission.READ_PUBLIC_PROFILES
  ]
};

export interface RouteConfig {
  path: string;
  component: React.ComponentType;
  roles: UserRole[];
  permissions?: Permission[];
  exact?: boolean;
}

export interface AuthUser {
  id: string;
  firstName: string;
  lastName: string;
  email: string;
  userType: UserRole;
  role: string;
  isActive: boolean;
  isVerified: boolean;
  permissions: Permission[];
}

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