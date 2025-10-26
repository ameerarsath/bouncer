import React, { useState, useEffect } from 'react';
import { Calendar, Clock, MapPin, Users, Shield, Star, Filter, Search, Plus, ChevronRight, AlertCircle, CheckCircle, XCircle, Bell, User, Settings, LogOut, Menu, X, RefreshCw, DollarSign, TrendingUp, Award, Eye, EyeOff, LayoutDashboard, BarChart3 } from 'lucide-react';
import axios from 'axios';
import { useAuth } from '../contexts/AuthContext';

const BouncerDashboard: React.FC = () => {
  const { logout } = useAuth();

  // Modern premium SaaS color palette
  const colors = {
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

  const [isAvailable, setIsAvailable] = useState(true);
  const [activeTab, setActiveTab] = useState<'dashboard' | 'bookings' | 'availability' | 'profile'>('dashboard');
  const [bookingRequests, setBookingRequests] = useState<any[]>([]);
  const [loading, setLoading] = useState(false);
  const [notifications, setNotifications] = useState(2);
  const [showMobileMenu, setShowMobileMenu] = useState(false);
  const [acceptingBooking, setAcceptingBooking] = useState<string | null>(null);

  // Get pending booking requests from API
  const pendingRequests = bookingRequests.filter(request => request.status === 'pending');

  // Fetch booking requests from API
  const fetchBookingRequests = async () => {
    setLoading(true);
    try {
      const response = await axios.get('/api/bookings/all');
      if (response.data?.requests) {
        setApiBookingRequests(response.data.requests);
      }
    } catch (error) {
      console.error('Error fetching booking requests:', error);
    } finally {
      setLoading(false);
    }
  };

  // Fetch booking requests on component mount
  useEffect(() => {
    fetchBookingRequests();
    // Refresh every 30 seconds to get new requests
    const interval = setInterval(fetchBookingRequests, 30000);
    return () => clearInterval(interval);
  }, []);

  // Accept booking request
  const handleAcceptBooking = async (bookingId: string) => {
    setAcceptingBooking(bookingId);
    try {
      const token = localStorage.getItem('access_token');
      if (!token) {
        throw new Error('Authentication required');
      }

      const response = await axios.post(`/api/bookings/${bookingId}/accept`, {}, {
        headers: {
          'Authorization': `Bearer ${token}`,
          'Content-Type': 'application/json'
        }
      });

      if (response.status === 200) {
        // Update local state
        setBookingRequests(prev =>
          prev.map(req =>
            req.id === bookingId
              ? { ...req, status: 'confirmed', acceptedAt: new Date().toISOString() }
              : req
          )
        );
        setNotifications(prev => Math.max(0, prev - 1));
        alert('Booking accepted successfully!');
      }
    } catch (error: any) {
      console.error('Error accepting booking:', error);
      alert(error.response?.data?.detail || 'Failed to accept booking');
    } finally {
      setAcceptingBooking(null);
    }
  };

  // Reject booking request
  const handleRejectBooking = async (bookingId: string, reason?: string) => {
    setAcceptingBooking(bookingId);
    try {
      const token = localStorage.getItem('access_token');
      if (!token) {
        throw new Error('Authentication required');
      }

      const response = await axios.post(`/api/bookings/${bookingId}/reject`, {
        reason: reason || 'Not available'
      }, {
        headers: {
          'Authorization': `Bearer ${token}`,
          'Content-Type': 'application/json'
        }
      });

      if (response.status === 200) {
        // Update local state
        setBookingRequests(prev =>
          prev.map(req =>
            req.id === bookingId
              ? { ...req, status: 'rejected', rejectedAt: new Date().toISOString(), rejectionReason: reason || 'Not available' }
              : req
          )
        );
        setNotifications(prev => Math.max(0, prev - 1));
        alert('Booking rejected');
      }
    } catch (error: any) {
      console.error('Error rejecting booking:', error);
      alert(error.response?.data?.detail || 'Failed to reject booking');
    } finally {
      setAcceptingBooking(null);
    }
  };

  const upcomingBookings = [
    {
      id: 1,
      title: 'Corporate Event Security',
      date: 'Dec 25, 2024',
      time: '6:00 PM - 12:00 AM',
      location: 'Grand Hotel Ballroom',
      status: 'Confirmed',
      pay: '$450'
    },
    {
      id: 2,
      title: 'Private Party',
      date: 'Dec 28, 2024',
      time: '8:00 PM - 2:00 AM',
      location: '123 Main Street',
      status: 'Confirmed',
      pay: '$300'
    },
    {
      id: 3,
      title: 'Wedding Security',
      date: 'Jan 2, 2025',
      time: '4:00 PM - 11:00 PM',
      location: 'Sunset Gardens',
      status: 'Confirmed',
      pay: '$525'
    }
  ];

  // Mobile Navigation
  const MobileNav = () => (
    <div className="md:hidden bg-white shadow-lg px-4 py-3 sticky top-0 z-40">
      <div className="flex items-center justify-between">
        <div className="flex items-center">
          <Shield className="h-8 w-8 text-blue-600" />
          <span className="ml-2 text-lg font-bold text-gray-900">SecureGuard</span>
        </div>
        <div className="flex items-center space-x-3">
          <button className="text-gray-500 hover:text-gray-700 relative">
            <Bell className="w-5 h-5" />
            {notifications > 0 && (
              <span className="absolute -top-1 -right-1 bg-red-500 text-white text-xs rounded-full w-4 h-4 flex items-center justify-center">
                {notifications > 9 ? '9+' : notifications}
              </span>
            )}
          </button>
          <button onClick={() => setShowMobileMenu(!showMobileMenu)}>
            {showMobileMenu ? <X className="w-6 h-6" /> : <Menu className="w-6 h-6" />}
          </button>
        </div>
      </div>

      {/* Mobile Menu */}
      {showMobileMenu && (
        <div className="absolute right-0 top-full left-0 bg-white border border-gray-200 rounded-lg shadow-lg z-50 mt-2">
          <div className="px-4 py-2 space-y-1">
            <button onClick={() => { setActiveTab('dashboard'); setShowMobileMenu(false); }} className="block w-full text-left px-3 py-2 text-gray-700 hover:bg-gray-50 rounded">Dashboard</button>
            <button onClick={() => { setActiveTab('bookings'); setShowMobileMenu(false); }} className="block w-full text-left px-3 py-2 text-gray-700 hover:bg-gray-50 rounded">My Bookings</button>
            <button onClick={() => { setActiveTab('availability'); setShowMobileMenu(false); }} className="block w-full text-left px-3 py-2 text-gray-700 hover:bg-gray-50 rounded">Availability</button>
            <button onClick={() => { setActiveTab('profile'); setShowMobileMenu(false); }} className="block w-full text-left px-3 py-2 text-gray-700 hover:bg-gray-50 rounded">Profile</button>
            <hr className="my-2" />
            <a href="#" className="block px-3 py-2 text-gray-700 hover:bg-gray-50 rounded">Settings</a>
            <a href="#" className="block px-3 py-2 text-gray-700 hover:bg-gray-50 rounded">Logout</a>
          </div>
        </div>
      )}
    </div>
  );

  const Sidebar = () => (
    <div className="w-64 min-h-screen border-r relative" style={{ backgroundColor: colors.surface, borderColor: colors.border }}>
      {/* Modern Header */}
      <div className="p-6 border-b" style={{ borderColor: colors.border }}>
        <div className="flex items-center space-x-3">
          <div
            className="w-10 h-10 rounded-xl flex items-center justify-center shadow-sm"
            style={{ backgroundColor: colors.primary }}
          >
            <Shield className="w-5 h-5 text-white" />
          </div>
          <div>
            <h1 className="text-lg font-bold" style={{ color: colors.text }}>SecureGuard</h1>
            <p className="text-xs font-medium" style={{ color: colors.textMuted, textTransform: 'uppercase', letterSpacing: '0.05em' }}>Professional Portal</p>
          </div>
        </div>
      </div>

      {/* User Profile Section */}
      <div className="px-6 py-4">
        <div
          className="p-4 rounded-xl border"
          style={{
            backgroundColor: colors.primaryLight,
            borderColor: colors.primaryLight,
            borderWidth: '1px'
          }}
        >
          <div className="flex items-center space-x-3">
            <div
              className="w-10 h-10 rounded-full flex items-center justify-center text-white font-semibold"
              style={{ backgroundColor: colors.primary }}
            >
              JD
            </div>
            <div className="flex-1 min-w-0">
              <p
                className="text-sm font-medium truncate"
                style={{ color: colors.text }}
              >
                John Doe
              </p>
              <p
                className="text-xs truncate"
                style={{ color: colors.textSecondary }}
              >
                Security Professional
              </p>
            </div>
          </div>
        </div>
      </div>

      {/* Navigation */}
      <nav className="px-4 space-y-1">
        {[
          { id: 'dashboard', name: 'Dashboard', icon: LayoutDashboard },
          { id: 'bookings', name: 'My Bookings', icon: Calendar },
          { id: 'availability', name: 'Availability', icon: Bell },
          { id: 'profile', name: 'Profile', icon: User }
        ].map((item) => {
          const Icon = item.icon;
          const isActive = activeTab === item.id;
          const hasNotifications = item.id === 'bookings' && notifications > 0;
          return (
            <button
              key={item.id}
              onClick={() => setActiveTab(item.id)}
              className="w-full flex items-center px-3 py-2.5 text-sm font-medium rounded-xl transition-all duration-200 group"
              style={{
                backgroundColor: isActive ? colors.primary : 'transparent',
                color: isActive ? 'white' : colors.textSecondary,
              }}
              onMouseEnter={(e) => {
                if (!isActive) {
                  e.target.style.backgroundColor = colors.surfaceHover;
                  e.target.style.color = colors.text;
                }
              }}
              onMouseLeave={(e) => {
                if (!isActive) {
                  e.target.style.backgroundColor = 'transparent';
                  e.target.style.color = colors.textSecondary;
                }
              }}
            >
              <Icon className="w-4 h-4 mr-3" />
              <span className="flex-1 text-left">{item.name}</span>
              {hasNotifications && (
                <span
                  className="px-2 py-0.5 rounded-full text-xs font-medium"
                  style={{
                    backgroundColor: isActive ? 'rgba(255,255,255,0.2)' : colors.errorLight,
                    color: isActive ? 'white' : colors.error
                  }}
                >
                  {notifications}
                </span>
              )}
            </button>
          );
        })}
      </nav>

      {/* Bottom Section */}
      <div className="absolute bottom-6 left-4 right-4">
        <div className="space-y-2">
          {/* Settings Link */}
          <button
            className="w-full flex items-center px-3 py-2.5 text-sm font-medium rounded-xl transition-all duration-200 group"
            style={{
              color: colors.textSecondary,
            }}
            onMouseEnter={(e) => {
              e.target.style.backgroundColor = colors.warningLight;
              e.target.style.color = colors.warning;
            }}
            onMouseLeave={(e) => {
              e.target.style.backgroundColor = 'transparent';
              e.target.style.color = colors.textSecondary;
            }}
          >
            <Settings className="w-4 h-4 mr-3" />
            <span className="flex-1 text-left">Settings</span>
          </button>

          {/* Logout */}
          <button
            onClick={logout}
            className="w-full flex items-center px-3 py-2.5 text-sm font-medium rounded-xl transition-all duration-200 group"
            style={{
              color: colors.textSecondary,
            }}
            onMouseEnter={(e) => {
              e.target.style.backgroundColor = colors.errorLight;
              e.target.style.color = colors.error;
            }}
            onMouseLeave={(e) => {
              e.target.style.backgroundColor = 'transparent';
              e.target.style.color = colors.textSecondary;
            }}
          >
            <LogOut className="w-4 h-4 mr-3" />
            <span className="flex-1 text-left">Sign Out</span>
          </button>
        </div>
      </div>
    </div>
  );

  const MainContent = () => {
    if (activeTab === 'dashboard') {
      return (
        <div className="p-8 space-y-8">
          <div>
            <h2 className="text-3xl font-bold mb-2" style={{ color: colors.text }}>Dashboard</h2>
            <p className="text-lg" style={{ color: colors.textSecondary }}>Manage your bookings and availability</p>
          </div>

          {/* Stats Cards */}
          <div className="grid md:grid-cols-3 gap-6">
            <div
              className="p-6 rounded-2xl border transition-all duration-300 hover:shadow-lg hover:scale-102"
              style={{
                borderColor: colors.border,
                backgroundColor: colors.surface,
                boxShadow: colors.shadowSmall
              }}
            >
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-sm font-medium" style={{ color: colors.textSecondary }}>Active Bookings</p>
                  <p className="text-3xl font-bold mt-1" style={{ color: colors.text }}>3</p>
                  <p className="text-sm mt-2" style={{ color: colors.success }}>+1 this week</p>
                </div>
                <div
                  className="w-12 h-12 rounded-xl flex items-center justify-center"
                  style={{ backgroundColor: colors.primaryLight }}
                >
                  <Calendar className="w-6 h-6" style={{ color: colors.primary }} />
                </div>
              </div>
            </div>

            <div
              className="p-6 rounded-2xl border transition-all duration-300 hover:shadow-lg hover:scale-102"
              style={{
                borderColor: colors.border,
                backgroundColor: colors.surface,
                boxShadow: colors.shadowSmall
              }}
            >
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-sm font-medium" style={{ color: colors.textSecondary }}>This Month</p>
                  <p className="text-3xl font-bold mt-1" style={{ color: colors.text }}>$2,450</p>
                  <p className="text-sm mt-2" style={{ color: colors.success }}>+15% from last</p>
                </div>
                <div
                  className="w-12 h-12 rounded-xl flex items-center justify-center"
                  style={{ backgroundColor: colors.successLight }}
                >
                  <DollarSign className="w-6 h-6" style={{ color: colors.success }} />
                </div>
              </div>
            </div>

            <div
              className="p-6 rounded-2xl border transition-all duration-300 hover:shadow-lg hover:scale-102"
              style={{
                borderColor: colors.border,
                backgroundColor: colors.surface,
                boxShadow: colors.shadowSmall
              }}
            >
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-sm font-medium" style={{ color: colors.textSecondary }}>Rating</p>
                  <p className="text-3xl font-bold mt-1" style={{ color: colors.text }}>4.9</p>
                  <p className="text-sm mt-2" style={{ color: colors.textMuted }}>From 48 clients</p>
                </div>
                <div
                  className="w-12 h-12 rounded-xl flex items-center justify-center"
                  style={{ backgroundColor: colors.warningLight }}
                >
                  <Star className="w-6 h-6" style={{ color: colors.warning }} />
                </div>
              </div>
            </div>
          </div>

          {/* Availability Card */}
          <div className="p-6 rounded-2xl shadow-sm border border-gray-200" style={{backgroundColor: '#FFFCF7'}}>
            <div className="flex items-center justify-between mb-4">
              <h3 className="text-xl font-bold text-blue-700">Availability Status</h3>
              <div className={`px-4 py-2 rounded-full text-sm font-medium ${
                isAvailable ? 'bg-green-100 text-green-800' : 'bg-red-100 text-red-800'
              }`}>
                {isAvailable ? 'Available' : 'Unavailable'}
              </div>
            </div>
            <p className="text-gray-600 mb-6">
              Toggle your availability to receive new booking requests
            </p>
            <div className="flex items-center space-x-4">
              <button
                onClick={() => setIsAvailable(!isAvailable)}
                className={`relative inline-flex h-6 w-11 items-center rounded-full transition-colors ${
                  isAvailable ? 'bg-blue-600' : 'bg-gray-300'
                }`}
              >
                <span
                  className={`inline-block h-4 w-4 transform rounded-full bg-white transition-transform ${
                    isAvailable ? 'translate-x-6' : 'translate-x-1'
                  }`}
                />
              </button>
              <span className="text-blue-700 font-medium">
                {isAvailable ? 'You are available for bookings' : 'You are not available for bookings'}
              </span>
            </div>
          </div>

          {/* New Booking Requests */}
          <div className="p-6 rounded-2xl shadow-sm border border-gray-200" style={{backgroundColor: '#FFFCF7'}}>
            <div className="flex items-center justify-between mb-6">
              <h3 className="text-xl font-bold text-blue-700">New Booking Requests</h3>
              <button
                onClick={fetchBookingRequests}
                disabled={loading}
                className="px-3 py-1 text-sm bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors disabled:opacity-50"
              >
                {loading ? 'Refreshing...' : 'Refresh'}
              </button>
            </div>
            <div className="space-y-4">
              {loading && pendingRequests.length === 0 ? (
                <div className="text-center py-8">
                  <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-600 mx-auto mb-2"></div>
                  <p className="text-gray-500">Loading booking requests...</p>
                </div>
              ) : pendingRequests.length > 0 ? (
                pendingRequests.map((request) => (
                  <div key={request.id} className="border border-gray-200 rounded-xl p-4 hover:shadow-md transition-shadow bg-white">
                    <div className="flex items-center justify-between">
                      <div className="flex-1">
                        <h4 className="font-bold text-gray-900">{request.eventName}</h4>
                        <p className="text-gray-600">{request.date} • {request.time}</p>
                        <p className="text-gray-500 text-sm">📍 {request.location}</p>
                        {request.description && (
                          <p className="text-gray-500 text-sm mt-1">{request.description}</p>
                        )}
                        <div className="flex items-center gap-4 mt-2">
                          <span className="text-xs bg-gray-100 text-gray-600 px-2 py-1 rounded-full">
                            ID: {request.id.slice(-8)}
                          </span>
                          <span className="text-xs bg-yellow-100 text-yellow-800 px-2 py-1 rounded-full">
                            {request.status || 'Pending'}
                          </span>
                          {request.createdAt && (
                            <span className="text-xs text-gray-500">
                              Posted: {new Date(request.createdAt).toLocaleDateString()}
                            </span>
                          )}
                        </div>
                      </div>
                      <div className="text-right space-y-2">
                        <p className="font-bold text-gray-900">${request.price}</p>
                        <div className="flex space-x-2">
                          <button
                            onClick={() => handleAcceptBooking(request.id)}
                            disabled={acceptingBooking === request.id}
                            className="px-3 py-1 bg-green-600 text-white text-sm rounded-lg hover:bg-green-700 transition-colors disabled:opacity-50 flex items-center space-x-1"
                          >
                            {acceptingBooking === request.id ? (
                              <RefreshCw className="w-3 h-3 animate-spin" />
                            ) : (
                              <CheckCircle className="w-3 h-3" />
                            )}
                            <span>{acceptingBooking === request.id ? 'Processing' : 'Accept'}</span>
                          </button>
                          <button
                            onClick={() => {
                              const reason = prompt('Reason for rejection (optional):');
                              handleRejectBooking(request.id, reason || undefined);
                            }}
                            disabled={acceptingBooking === request.id}
                            className="px-3 py-1 border border-red-300 text-red-700 text-sm rounded-lg hover:bg-red-50 transition-colors disabled:opacity-50 flex items-center space-x-1"
                          >
                            <XCircle className="w-3 h-3" />
                            <span>Decline</span>
                          </button>
                        </div>
                      </div>
                    </div>
                  </div>
                ))
              ) : (
                <div className="text-center py-8 text-gray-500">
                  <span className="text-4xl mb-2 block">📝</span>
                  <p className="font-medium">No new requests</p>
                  <p className="text-sm">New booking requests will appear here</p>
                </div>
              )}
            </div>
          </div>

          {/* Upcoming Bookings */}
          <div className="p-6 rounded-2xl shadow-sm border border-gray-200" style={{backgroundColor: '#FFFCF7'}}>
            <h3 className="text-xl font-bold text-blue-700 mb-6">Upcoming Bookings</h3>
            <div className="space-y-4">
              {upcomingBookings.map((booking) => (
                <div key={booking.id} className="border border-gray-200 rounded-xl p-4 hover:shadow-md transition-shadow">
                  <div className="flex items-center justify-between">
                    <div className="flex-1">
                      <h4 className="font-bold text-gray-900">{booking.title}</h4>
                      <p className="text-gray-600">{booking.date} • {booking.time}</p>
                      <p className="text-gray-500 text-sm">📍 {booking.location}</p>
                    </div>
                    <div className="text-right space-y-2">
                      <p className="font-bold text-gray-900">{booking.pay}</p>
                      <span className={`px-3 py-1 rounded-full text-xs font-medium ${
                        booking.status === 'Accepted'
                          ? 'bg-green-100 text-green-800'
                          : 'bg-yellow-100 text-yellow-800'
                      }`}>
                        {booking.status}
                      </span>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>
      );
    }

    return (
      <div className="p-8">
        <h2 className="text-3xl font-bold text-gray-900 mb-4">
          {activeTab.charAt(0).toUpperCase() + activeTab.slice(1)}
        </h2>
        <div className="p-8 rounded-lg border" style={{backgroundColor: colors.surface, borderColor: colors.border}}>
          <p className="text-gray-600">This section is under development.</p>
        </div>
      </div>
    );
  };

  return (
    <div className="min-h-screen flex" style={{
      backgroundColor: colors.background
    }}>
      <div className="hidden md:block">
        <Sidebar />
      </div>
      <div className="flex-1" style={{backgroundColor: colors.background}}>
        <div className="md:hidden">
          <MobileNav />
        </div>
        <MainContent />
      </div>
    </div>
  );
};

export default BouncerDashboard;