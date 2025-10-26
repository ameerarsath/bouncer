import React, { useState } from 'react';
import { useAuth, UserType } from '../contexts/AuthContext';

interface RoleBasedLoginProps {
  userType: UserType;
  onBack: () => void;
  onLoginSuccess: (userType: UserType) => void;
  onRegisterClick?: () => void;
}

const RoleBasedLogin: React.FC<RoleBasedLoginProps> = ({ userType, onBack, onLoginSuccess, onRegisterClick }) => {
  const { login } = useAuth();
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [showPassword, setShowPassword] = useState(false);
  const [isLoading, setIsLoading] = useState(false);
  const [rememberMe, setRememberMe] = useState(false);
  const [error, setError] = useState('');
  const [successMessage, setSuccessMessage] = useState('');

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setIsLoading(true);
    setError('');
    setSuccessMessage('');

    try {
      // Validate input fields
      if (!email || !password) {
        setError('Please fill in all fields');
        setIsLoading(false);
        return;
      }

      if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) {
        setError('Please enter a valid email address');
        setIsLoading(false);
        return;
      }

      // Simulate login delay
      await new Promise(resolve => setTimeout(resolve, 1500));

      // Attempt login using auth context
      const loginSuccess = await login(email, password, userType);

      if (loginSuccess) {
        // Success - show message and redirect
        const userTypeCapitalized = userType.charAt(0).toUpperCase() + userType.slice(1);
        setSuccessMessage(`${userTypeCapitalized} login successful! Redirecting...`);

        setTimeout(() => {
          onLoginSuccess(userType);
        }, 1000);
      } else {
        setError('Invalid email or password. Please check your credentials and try again.');
      }

    } catch (err: any) {
      setError('Login failed. Please try again.');
    } finally {
      setIsLoading(false);
    }
  };

  const getThemeConfig = () => {
    // Modern premium SaaS color palette
    const modernColors = {
      primary: '#6366f1',        // Modern indigo
      primaryHover: '#4f46e5',
      primaryLight: '#eef2ff',
      secondary: '#f97316',      // Modern orange
      secondaryHover: '#ea580c',
      background: '#fafbfc',     // Clean white
      surface: '#ffffff',        // Pure white
      surfaceHover: '#f9fafb',   // Subtle gray
      text: '#1e293b',           // Dark text
      textSecondary: '#64748b',   // Muted text
      textMuted: '#94a3b8',      // Light text
      border: '#e2e8f0',         // Light border
      borderLight: '#f1f5f9',    // Lighter border
      error: '#ef4444',          // Modern red
      errorLight: '#fef2f2',
      success: '#10b981',        // Modern green
      successLight: '#ecfdf5',
      warning: '#f59e0b',        // Modern amber
      warningLight: '#fffbeb',
      shadow: '0 20px 25px -5px rgba(0, 0, 0, 0.1), 0 10px 10px -5px rgba(0, 0, 0, 0.04)',
      shadowSmall: '0 4px 6px -1px rgba(0, 0, 0, 0.1), 0 2px 4px -1px rgba(0, 0, 0, 0.06)',
    };

    return {
      primary: modernColors.primary,
      primaryHover: modernColors.primaryHover,
      primaryLight: modernColors.primaryLight,
      secondary: modernColors.secondary,
      secondaryHover: modernColors.secondaryHover,
      background: modernColors.background,
      surface: modernColors.surface,
      surfaceHover: modernColors.surfaceHover,
      text: modernColors.text,
      textSecondary: modernColors.textSecondary,
      textMuted: modernColors.textMuted,
      border: modernColors.border,
      borderLight: modernColors.borderLight,
      error: modernColors.error,
      errorLight: modernColors.errorLight,
      success: modernColors.success,
      successLight: modernColors.successLight,
      warning: modernColors.warning,
      warningLight: modernColors.warningLight,
      shadow: modernColors.shadow,
      shadowSmall: modernColors.shadowSmall,
      title: userType === 'admin' ? 'Welcome back, Administrator' :
            userType === 'user' ? 'Welcome back, Client' :
            userType === 'bouncer' ? 'Welcome back, Professional' : 'Welcome back',
      subtitle: userType === 'admin' ? 'Access your system administration dashboard' :
                userType === 'user' ? 'Access your client dashboard and manage bookings' :
                userType === 'bouncer' ? 'Access your professional dashboard and manage assignments' : 'Access your dashboard',
    };
  };

  const theme = getThemeConfig();

  return (
    <div className="min-h-screen flex" style={{ backgroundColor: theme.background }}>
      {/* Left Side - Branding */}
      <div className="hidden lg:flex lg:w-1/2 bg-gradient-to-br from-indigo-500 to-purple-600 p-12 items-center justify-center relative overflow-hidden">
        <div className="absolute inset-0 bg-black/10" />
        <div className="relative z-10 text-center text-white max-w-md">
          <div className="mb-8">
            <div className="w-20 h-20 bg-white/20 backdrop-blur-sm rounded-2xl flex items-center justify-center mx-auto mb-6 border border-white/30">
              <span className="text-3xl font-bold">SG</span>
            </div>
            <h1 className="text-4xl font-bold mb-4">SecureGuard</h1>
            <p className="text-xl text-white/90">Professional Security Services Platform</p>
          </div>
          <div className="space-y-4 text-white/80">
            <div className="flex items-center space-x-3">
              <span>Verified Security Professionals</span>
            </div>
            <div className="flex items-center space-x-3">
              <span>Real-time Availability</span>
            </div>
            <div className="flex items-center space-x-3">
              <span>Secure Instant Booking</span>
            </div>
          </div>
        </div>
      </div>

      {/* Right Side - Login Form */}
      <div className="flex-1 flex items-center justify-center p-8">
        <div className="w-full max-w-md">
          {/* Back Button */}
          <button
            onClick={onBack}
            className="mb-6 text-sm hover:text-primary transition-colors"
            style={{ color: theme.textSecondary }}
          >
            Back to selection
          </button>

          {/* Form Container */}
          <div className="rounded-2xl p-8" style={{ backgroundColor: theme.surface, boxShadow: theme.shadow }}>
            {/* Logo for mobile */}
            <div className="lg:hidden text-center mb-8">
              <div className="w-16 h-16 rounded-2xl flex items-center justify-center mx-auto mb-4" style={{ backgroundColor: theme.primary }}>
                <span className="text-2xl font-bold text-white">SG</span>
              </div>
              <h1 className="text-2xl font-bold mb-2" style={{ color: theme.text }}>SecureGuard</h1>
            </div>

            {/* Header */}
            <div className="mb-8">
              <h2 className="text-3xl font-bold mb-2" style={{ color: theme.text }}>{theme.title}</h2>
              <p className="text-sm" style={{ color: theme.textSecondary }}>{theme.subtitle}</p>
            </div>
          {/* Error Message */}
          {error && (
            <div className="mb-6 p-4 rounded-xl border" style={{ backgroundColor: theme.errorLight, borderColor: theme.error, borderWidth: '1px' }}>
              <p className="text-sm font-medium" style={{ color: theme.error }}>{error}</p>
            </div>
          )}

          {/* Success Message */}
          {successMessage && (
            <div className="mb-6 p-4 rounded-xl border" style={{ backgroundColor: theme.successLight, borderColor: theme.success, borderWidth: '1px' }}>
              <p className="text-sm font-medium" style={{ color: theme.success }}>{successMessage}</p>
            </div>
          )}

          <form className="space-y-6" onSubmit={handleSubmit}>
            <div>
              <label htmlFor="email" className="block text-sm font-medium mb-2" style={{ color: theme.text }}>
                Email Address
              </label>
              <input
                id="email"
                name="email"
                type="email"
                autoComplete="email"
                required
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                className="block w-full px-4 py-3 rounded-xl border transition-all duration-200 focus:outline-none focus:ring-2 placeholder:text-gray-400"
                style={{
                  borderColor: theme.border,
                  backgroundColor: theme.surface,
                  color: theme.text,
                }}
                onFocus={(e) => {
                  e.target.style.borderColor = theme.primary;
                  e.target.style.boxShadow = `0 0 0 3px ${theme.primaryLight}`;
                }}
                onBlur={(e) => {
                  e.target.style.borderColor = theme.border;
                  e.target.style.boxShadow = 'none';
                }}
                placeholder="name@example.com"
              />
            </div>

            <div>
              <label htmlFor="password" className="block text-sm font-medium mb-2" style={{ color: theme.text }}>
                Password
              </label>
              <div className="relative">
                <input
                  id="password"
                  name="password"
                  type={showPassword ? 'text' : 'password'}
                  autoComplete="current-password"
                  required
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  className="block w-full px-4 py-3 pr-12 rounded-xl border transition-all duration-200 focus:outline-none focus:ring-2 placeholder:text-gray-400"
                  style={{
                    borderColor: theme.border,
                    backgroundColor: theme.surface,
                    color: theme.text,
                  }}
                  onFocus={(e) => {
                    e.target.style.borderColor = theme.primary;
                    e.target.style.boxShadow = `0 0 0 3px ${theme.primaryLight}`;
                  }}
                  onBlur={(e) => {
                    e.target.style.borderColor = theme.border;
                    e.target.style.boxShadow = 'none';
                  }}
                  placeholder="Enter your password"
                />
                {/* Password visibility toggle removed */}
              </div>
            </div>

            <div className="flex items-center">
              <input
                id="remember-me"
                name="remember-me"
                type="checkbox"
                checked={rememberMe}
                onChange={(e) => setRememberMe(e.target.checked)}
                className="h-4 w-4 rounded border-2 transition-colors"
                style={{
                  borderColor: theme.border,
                  backgroundColor: rememberMe ? theme.primary : 'transparent',
                }}
              />
              <label htmlFor="remember-me" className="ml-2 block text-sm font-medium" style={{ color: theme.text }}>
                Remember me
              </label>
            </div>

            <div>
              <button
                type="submit"
                disabled={isLoading}
                className="w-full py-3 px-4 text-white font-semibold rounded-xl transition-all duration-200 disabled:opacity-50 disabled:cursor-not-allowed transform hover:scale-[1.02] active:scale-[0.98] shadow-lg hover:shadow-xl"
                style={{
                  backgroundColor: isLoading ? theme.textSecondary : theme.primary,
                  boxShadow: theme.shadowSmall,
                }}
                onMouseEnter={(e) => !isLoading && (e.target.style.backgroundColor = theme.primaryHover)}
                onMouseLeave={(e) => !isLoading && (e.target.style.backgroundColor = theme.primary)}
              >
                {isLoading ? 'Signing in...' : 'Sign In'}
              </button>
            </div>

            {/* Register Link - Removed as requested */}
          </form>
        </div>
      </div>
    </div>
  );
};

export default RoleBasedLogin;