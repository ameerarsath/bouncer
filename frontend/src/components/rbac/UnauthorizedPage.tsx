import React from 'react';

// Import RBAC types from centralized types file
import { UserRole } from '../../types/rbac-types';

interface UnauthorizedPageProps {
  message: string;
  userRole?: UserRole;
}

const UnauthorizedPage: React.FC<UnauthorizedPageProps> = ({ message, userRole }) => {
  const getRoleIcon = (role?: UserRole) => {
    switch (role) {
      case UserRole.ADMIN:
        return '👑';
      case UserRole.USER:
        return '👤';
      case UserRole.BOUNCER:
        return '🛡️';
      default:
        return '🔒';
    }
  };

  const getRoleName = (role?: UserRole) => {
    switch (role) {
      case UserRole.ADMIN:
        return 'Administrator';
      case UserRole.USER:
        return 'Customer';
      case UserRole.BOUNCER:
        return 'Security Professional';
      default:
        return 'User';
    }
  };

  return (
    <div className="min-h-screen flex items-center justify-center bg-gradient-to-br from-red-50 to-orange-50">
      <div className="max-w-md w-full text-center p-8">
        <div className="mb-6">
          <div className="mx-auto h-16 w-16 bg-red-100 rounded-full flex items-center justify-center mb-4">
            <span className="text-2xl">{getRoleIcon(userRole)}</span>
          </div>
          <div className="mx-auto h-12 w-12 bg-red-600 rounded-full flex items-center justify-center">
            <svg className="h-6 w-6 text-white" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-2.5L13.732 4c-.77-.833-1.964-.833-2.732 0L3.732 16.5c-.77.833.192 2.5 1.732 2.5z" />
            </svg>
          </div>
        </div>

        <h1 className="text-2xl font-bold text-red-900 mb-2">
          Access Denied
        </h1>

        <p className="text-red-700 mb-4">
          {message}
        </p>

        {userRole && (
          <div className="mb-6 p-4 bg-red-100 rounded-lg">
            <p className="text-sm text-red-800">
              You are logged in as: <strong>{getRoleName(userRole)}</strong>
            </p>
          </div>
        )}

        <div className="space-y-3">
          <div className="text-sm text-gray-600">
            <p className="mb-2">If you believe this is an error, please:</p>
            <ul className="text-left space-y-1">
              <li>• Contact your system administrator</li>
              <li>• Verify you have the correct role permissions</li>
              <li>• Try logging out and logging back in</li>
            </ul>
          </div>

          <button
            onClick={() => window.location.reload()}
            className="w-full bg-red-600 text-white py-2 px-4 rounded-lg hover:bg-red-700 transition-colors"
          >
            Refresh Page
          </button>
        </div>
      </div>
    </div>
  );
};

export default UnauthorizedPage;