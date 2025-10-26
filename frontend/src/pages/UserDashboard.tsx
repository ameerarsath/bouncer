import React, { useState, useEffect } from 'react';
import { Calendar, Clock, MapPin, Users, Shield, Star, Filter, Search, Plus, ChevronRight, AlertCircle, CheckCircle, XCircle, Bell, User, Settings, LogOut, Menu, X, LayoutDashboard } from 'lucide-react';
import axios from 'axios';
import { useAuth } from '../contexts/AuthContext';
import BouncerData from '../components/BouncerData';

interface Booking {
  id: string;
  eventName: string;
  location: string;
  date: string;
  time: string;
  price: number;
  status: 'pending' | 'confirmed' | 'rejected' | 'completed';
  bouncerName?: string;
  bouncerEmail?: string;
  bouncerAvatar?: string;
  createdAt: string;
  rejectionReason?: string;
}

interface User {
  name: string;
  email: string;
  id: string;
  role: string;
  }

const UserDashboard: React.FC = () => {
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
    gradient: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
  };

  const [user] = useState<User>({
    name: 'John Doe',
    email: 'john@example.com',
    id: 'user-1',
    role: 'user'
  });

  const [bookings, setBookings] = useState<Booking[]>([]);
  const [showBookingModal, setShowBookingModal] = useState(false);
  const [activeTab, setActiveTab] = useState<'dashboard' | 'bouncers' | 'book' | 'bookings' | 'history' | 'profile'>('dashboard');
  const [showMobileMenu, setShowMobileMenu] = useState(false);
  const [notifications, setNotifications] = useState(3);

  // Form states for Want Bouncer
  const [eventName, setEventName] = useState('');
  const [location, setLocation] = useState('');
  const [date, setDate] = useState('');
  const [time, setTime] = useState('');
  const [price, setPrice] = useState('');
  const [description, setDescription] = useState('');
  const [errors, setErrors] = useState<{[key: string]: string}>({});
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [submitError, setSubmitError] = useState('');
  const [showWantBouncerForm, setShowWantBouncerForm] = useState(false);
  const [showStartBooking, setShowStartBooking] = useState(false);
  const [bookingType, setBookingType] = useState<'individual' | 'group' | null>(null);
  const [selectedBouncers, setSelectedBouncers] = useState<any[]>([]);
  const [bookingRequests, setBookingRequests] = useState<any[]>([]);

  // Mock data
  useEffect(() => {
    setBookings([
      {
        id: '1',
        eventName: 'Corporate Annual Gala',
        location: '123 Main St, New York, NY',
        date: '2024-12-20',
        time: '19:00',
        price: 1500,
        status: 'confirmed',
        bouncerName: 'Mike Johnson',
        bouncerEmail: 'mike@secureguard.com',
        bouncerAvatar: 'MJ',
        createdAt: '2024-12-15T10:30:00Z'
      },
      {
        id: '2',
        eventName: 'Private Birthday Party',
        location: '456 Oak Ave, Brooklyn, NY',
        date: '2024-12-25',
        time: '20:00',
        price: 500,
        status: 'pending',
        createdAt: '2024-12-18T14:20:00Z'
      },
      {
        id: '3',
        eventName: 'Corporate Event Security',
        location: '789 Business Ave, Manhattan, NY',
        date: '2024-12-22',
        time: '18:00',
        price: 800,
        status: 'rejected',
        bouncerName: 'Sarah Wilson',
        bouncerEmail: 'sarah@secureguard.com',
        bouncerAvatar: 'SW',
        rejectionReason: 'Already booked for that date',
        createdAt: '2024-12-18T09:15:00Z'
      }
    ]);
  }, []);

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'pending': return 'bg-yellow-100 text-yellow-800 border-yellow-200';
      case 'confirmed': return 'bg-green-100 text-green-800 border-green-200';
      case 'rejected': return 'bg-red-100 text-red-800 border-red-200';
      case 'completed': return 'bg-blue-100 text-blue-800 border-blue-200';
      default: return 'bg-gray-100 text-gray-800 border-gray-200';
    }
  };

  const getStatusIcon = (status: string) => {
    switch (status) {
      case 'pending': return <Clock className="w-4 h-4" />;
      case 'confirmed': return <CheckCircle className="w-4 h-4" />;
      case 'rejected': return <XCircle className="w-4 h-4" />;
      case 'completed': return <CheckCircle className="w-4 h-4" />;
      default: return <AlertCircle className="w-4 h-4" />;
    }
  };

  const filteredBookings = bookings.filter(booking => {
    if (activeTab === 'overview') return true;
    if (activeTab === 'bookings') return true;
    return true; // All bookings for bookings tab
  });

  const MobileNav = () => (
    <div className="md:hidden bg-white border-b border-gray-200 px-4 py-3">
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
        <div className="absolute right-0 top-full left-0 bg-white border border-gray-200 rounded-lg shadow-lg z-50">
          <div className="px-4 py-2 space-y-1">
            <a href="#" className="block px-3 py-2 text-gray-700 hover:bg-gray-50 rounded">Dashboard</a>
            <a href="#" className="block px-3 py-2 text-gray-700 hover:bg-gray-50 rounded">Browse Bouncers</a>
            <a href="#" className="block px-3 py-2 text-gray-700 hover:bg-gray-50 rounded">My Bookings</a>
            <a href="#" className="block px-3 py-2 text-gray-700 hover:bg-gray-50 rounded">Profile</a>
            <a href="#" className="block px-3 py-2 text-gray-700 hover:bg-gray-50 rounded">Settings</a>
            <a href="#" className="block px-3 py-2 text-gray-700 hover:bg-gray-50 rounded">Logout</a>
          </div>
        </div>
      )}
    </div>
  );

  // Helper function to get full name
  const getFullName = () => {
    if (!user) return 'User';
    return user.name;
  };

  // Helper function to get initials
  const getInitials = () => {
    if (!user) return 'U';
    return user.name.split(' ').map(n => n[0]).join('').toUpperCase();
  };

  // Mock functions for bouncer data and booking
  const getAvailableBouncers = () => [
    {
      id: '1',
      firstName: 'Mike',
      lastName: 'Johnson',
      rating: 4.9,
      experience: '8 years',
      hourlyRate: 45,
      location: 'New York, NY',
      completedJobs: 156,
      bio: 'Experienced security professional specializing in corporate events and private security.',
      specialties: ['Corporate Events', 'VIP Protection', 'Crowd Control']
    },
    {
      id: '2',
      firstName: 'Sarah',
      lastName: 'Wilson',
      rating: 4.8,
      experience: '6 years',
      hourlyRate: 40,
      location: 'Brooklyn, NY',
      completedJobs: 124,
      bio: 'Expert in event security with background in law enforcement.',
      specialties: ['Event Security', 'Access Control', 'Emergency Response']
    },
    {
      id: '3',
      firstName: 'David',
      lastName: 'Brown',
      rating: 4.7,
      experience: '10 years',
      hourlyRate: 50,
      location: 'Manhattan, NY',
      completedJobs: 203,
      bio: 'Senior security specialist with extensive experience in high-profile events.',
      specialties: ['High-Security Events', 'Risk Assessment', 'Team Leadership']
    }
  ];

  const createBookingRequest = async (bookingData: any) => {
    // Mock API call
    const newRequest = {
      id: Date.now().toString(),
      ...bookingData,
      status: 'pending',
      createdAt: new Date().toISOString()
    };
    setBookingRequests(prev => [...prev, newRequest]);
    return newRequest;
  };

  const makeBooking = async (bookingData: any) => {
    // Mock API call
    const newBooking = {
      id: Date.now().toString(),
      ...bookingData,
      status: 'confirmed',
      createdAt: new Date().toISOString()
    };
    setBookings(prev => [...prev, newBooking]);
    return newBooking;
  };

  const recentBookings = [
    {
      id: 1,
      title: 'Wedding Security',
      date: 'Dec 25, 2024',
      time: '4:00 PM - 11:00 PM',
      location: 'Sunset Gardens',
      status: 'Completed',
      bouncer: 'Mike Johnson',
      amount: '$525'
    },
    {
      id: 2,
      title: 'Birthday Party',
      date: 'Dec 28, 2024',
      time: '7:00 PM - 1:00 AM',
      location: '123 Oak Street',
      status: 'Confirmed',
      bouncer: 'Sarah Wilson',
      amount: '$350'
    },
    {
      id: 3,
      title: 'Corporate Event',
      date: 'Jan 5, 2025',
      time: '6:00 PM - 12:00 AM',
      location: 'Business Center',
      status: 'Pending',
      bouncer: 'Pending Assignment',
      amount: '$480'
    }
  ];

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
            <p className="text-xs font-medium" style={{ color: colors.textMuted, textTransform: 'uppercase', letterSpacing: '0.05em' }}>Client Portal</p>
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
              {getInitials()}
            </div>
            <div className="flex-1 min-w-0">
              <p
                className="text-sm font-medium truncate"
                style={{ color: colors.text }}
              >
                {getFullName()}
              </p>
              <p
                className="text-xs truncate"
                style={{ color: colors.textSecondary }}
              >
                {user?.email}
              </p>
            </div>
          </div>
        </div>
      </div>

      {/* Navigation */}
      <nav className="px-4 space-y-1">
        {[
          { id: 'dashboard', name: 'Dashboard', icon: LayoutDashboard },
          { id: 'bouncers', name: 'Bouncers', icon: Users },
          { id: 'book', name: 'Book Security', icon: Shield },
          { id: 'bookings', name: 'My Bookings', icon: Calendar },
          { id: 'history', name: 'History', icon: Clock },
          { id: 'profile', name: 'Profile', icon: User }
        ].map((item) => {
          const Icon = item.icon;
          const isActive = activeTab === item.id;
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
              {item.id === 'bookings' && bookings.length > 0 && (
                <span
                  className="px-2 py-0.5 rounded-full text-xs font-medium"
                  style={{
                    backgroundColor: isActive ? 'rgba(255,255,255,0.2)' : colors.primaryLight,
                    color: isActive ? 'white' : colors.primary
                  }}
                >
                  {bookings.length}
                </span>
              )}
            </button>
          );
        })}
      </nav>

      {/* Bottom Section */}
      <div className="absolute bottom-6 left-4 right-4">
        <div className="space-y-2">
          {/* Support Link */}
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
            <span className="flex-1 text-left">Support</span>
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
        <div className="p-6 space-y-6" style={{ backgroundColor: colors.background }}>
          <div>
            <h1 className="text-3xl font-bold mb-2" style={{ color: colors.text }}>
              Welcome back, {user?.name?.split(' ')[0] || 'User'}!
            </h1>
            <p className="text-lg" style={{ color: colors.textSecondary }}>Manage your security bookings and services</p>
          </div>

          {/* Quick Actions */}
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div className="p-4 border rounded" style={{ borderColor: colors.border }}>
              <h3 className="font-medium mb-3" style={{ color: colors.text }}>Book Security</h3>
              <p className="text-sm mb-4" style={{ color: colors.textSecondary }}>Find available professionals for your event</p>
              <button
                onClick={() => setShowStartBooking(true)}
                className="w-full py-2 px-4 rounded text-white font-medium transition-colors"
                style={{ backgroundColor: colors.primary }}
                onMouseEnter={(e) => e.target.style.backgroundColor = colors.primaryHover}
                onMouseLeave={(e) => e.target.style.backgroundColor = colors.primary}
              >
                Browse Professionals
              </button>
            </div>

            <div className="p-4 border rounded" style={{ borderColor: colors.border }}>
              <h3 className="font-medium mb-3" style={{ color: colors.text }}>Post Request</h3>
              <p className="text-sm mb-4" style={{ color: colors.textSecondary }}>Post your event requirements</p>
              <button
                onClick={() => setShowWantBouncerForm(true)}
                className="w-full py-2 px-4 rounded text-white font-medium transition-colors"
                style={{ backgroundColor: colors.success }}
                onMouseEnter={(e) => e.target.style.backgroundColor = '#047857'}
                onMouseLeave={(e) => e.target.style.backgroundColor = colors.success}
              >
                Create Request
              </button>
            </div>
          </div>

          {/* Stats */}
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div className="p-4 border rounded" style={{ borderColor: colors.border }}>
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-sm" style={{ color: colors.textSecondary }}>Active Bookings</p>
                  <p className="text-2xl font-semibold" style={{ color: colors.text }}>2</p>
                </div>
                <div className="w-10 h-10 rounded flex items-center justify-center" style={{ backgroundColor: colors.success + '20' }}>
                  <Calendar className="w-5 h-5" style={{ color: colors.success }} />
                </div>
              </div>
            </div>

            <div className="p-4 border rounded" style={{ borderColor: colors.border }}>
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-sm" style={{ color: colors.textSecondary }}>Total Spent</p>
                  <p className="text-2xl font-semibold" style={{ color: colors.text }}>$1,355</p>
                </div>
                <div className="w-10 h-10 rounded flex items-center justify-center" style={{ backgroundColor: colors.warning + '20' }}>
                  <Shield className="w-5 h-5" style={{ color: colors.warning }} />
                </div>
              </div>
            </div>
          </div>

          {/* Recent Bookings */}
          <div className="p-6 rounded-lg shadow-lg" style={{backgroundColor: '#FFFFFF'}}>
            <h3 className="text-xl font-bold mb-6" style={{color: '#1E293B'}}>Recent Bookings</h3>
            <div className="space-y-4">
              {recentBookings.map((booking) => (
                <div key={booking.id} className="rounded-lg p-4 transition-all duration-300 hover:shadow-lg hover:scale-102" style={{backgroundColor: '#FFFFFF', boxShadow: '0 4px 6px -1px rgba(0, 0, 0, 0.1)'}}>
                  <div className="flex items-center justify-between">
                    <div className="flex-1">
                      <h4 className="font-bold" style={{color: '#1E293B'}}>{booking.title}</h4>
                      <p style={{color: '#475569'}}>{booking.date} • {booking.time}</p>
                      <p className="text-sm" style={{color: '#475569'}}>{booking.location}</p>
                      <p className="text-sm" style={{color: '#475569'}}>Professional: {booking.bouncer}</p>
                    </div>
                    <div className="text-right space-y-2">
                      <p className="font-bold" style={{color: '#1E293B'}}>{booking.amount}</p>
                      <span className={`px-3 py-1 rounded-full text-xs font-medium ${
                        booking.status === 'Completed' ? 'bg-green-100 text-green-800' :
                        booking.status === 'Confirmed' ? 'bg-blue-100 text-blue-800' :
                        'bg-yellow-100 text-yellow-800'
                      }`}>
                        {booking.status}
                      </span>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          </div>

          {/* Available Bouncers Preview */}
          <div className="p-6 rounded-lg shadow-lg" style={{backgroundColor: '#FFFFFF'}}>
            <div className="flex items-center justify-between mb-6">
              <h3 className="text-xl font-bold" style={{color: '#1E293B'}}>Available Professionals</h3>
              <button
                onClick={() => setActiveTab('book')}
                className="px-3 py-1 rounded-lg font-medium text-sm transition-all duration-200 hover:shadow-md hover:scale-105"
                style={{color: '#2563EB', backgroundColor: 'transparent'}}
                onMouseEnter={(e) => {
                  e.target.style.backgroundColor = '#EBF4FF';
                  e.target.style.color = '#1D4ED8';
                }}
                onMouseLeave={(e) => {
                  e.target.style.backgroundColor = 'transparent';
                  e.target.style.color = '#2563EB';
                }}
              >
                View All →
              </button>
            </div>
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
              {[
                { name: 'Mike Johnson', rating: 4.9, experience: '8 years', rate: '$45/hr' },
                { name: 'Sarah Wilson', rating: 4.8, experience: '6 years', rate: '$40/hr' },
                { name: 'David Brown', rating: 4.7, experience: '10 years', rate: '$50/hr' }
              ].map((bouncer, index) => (
                <div key={index} className="rounded-lg p-4 transition-all duration-300 hover:shadow-lg hover:scale-102" style={{backgroundColor: '#FFFFFF', boxShadow: '0 4px 6px -1px rgba(0, 0, 0, 0.1)'}}>
                  <div className="flex items-center space-x-3 mb-3">
                    <div className="p-2 rounded-full" style={{backgroundColor: '#2563EB'}}>
                      <span className="text-white font-bold text-sm">
                        {bouncer.name.split(' ').map(n => n[0]).join('')}
                      </span>
                    </div>
                    <div>
                      <p className="font-medium" style={{color: '#1E293B'}}>{bouncer.name}</p>
                      <div className="flex items-center space-x-1">
                        <Star className="w-4 h-4 text-yellow-400" />
                        <span className="text-sm" style={{color: '#475569'}}>{bouncer.rating}</span>
                      </div>
                    </div>
                  </div>
                  <div className="text-sm space-y-1" style={{color: '#475569'}}>
                    <p>{bouncer.experience} experience</p>
                    <p>{bouncer.rate}</p>
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>
      );
    }

    if (activeTab === 'bouncers') {
      return (
        <div className="p-4 md:p-6 lg:p-8">
          <BouncerData onBouncerSelect={(bouncer) => {
            // Handle bouncer selection - can be used for booking
            console.log('Selected bouncer:', bouncer);
          }} />
        </div>
      );
    }

    if (activeTab === 'book') {
      const availableBouncers = getAvailableBouncers();

      return (
        <div className="p-4 md:p-6 lg:p-8 space-y-6">
          <div>
            <h2 className="text-3xl font-bold mb-2" style={{color: '#1E293B'}}>Book Security</h2>
            <p style={{color: '#475569'}}>Browse and select professional security experts for your event</p>
          </div>

          {/* Quick Action Buttons */}
          <div className="flex space-x-4">
            <button
              onClick={() => setShowWantBouncerForm(true)}
              className="px-6 py-3 rounded-lg font-medium transition-all duration-200 hover:shadow-lg hover:scale-105"
              style={{backgroundColor: '#10B981', color: '#FFFFFF'}}
              onMouseEnter={(e) => e.target.style.backgroundColor = '#059669'}
              onMouseLeave={(e) => e.target.style.backgroundColor = '#10B981'}
            >
              + Post Event Request
            </button>
            <button
              onClick={() => setShowStartBooking(true)}
              className="px-6 py-3 rounded-lg font-medium transition-all duration-200 hover:shadow-lg hover:scale-105"
              style={{backgroundColor: '#2563EB', color: '#FFFFFF'}}
              onMouseEnter={(e) => e.target.style.backgroundColor = '#1D4ED8'}
              onMouseLeave={(e) => e.target.style.backgroundColor = '#2563EB'}
            >
              Browse Available Bouncers
            </button>
          </div>

          {/* Available Bouncers Grid */}
          <div className="p-6 rounded-lg shadow-lg" style={{backgroundColor: '#FFFFFF'}}>
            <h3 className="text-xl font-bold mb-6" style={{color: '#1E293B'}}>Available Security Professionals</h3>

            {availableBouncers.length === 0 ? (
              <div className="text-center py-12">
                <Users className="w-12 h-12 text-gray-400 mx-auto mb-4" />
                <h4 className="text-lg font-semibold mb-2" style={{color: '#1E293B'}}>No Bouncers Available</h4>
                <p style={{color: '#475569'}}>All professionals are currently busy. Please try again later or post a request.</p>
              </div>
            ) : (
              <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
                {availableBouncers.map((bouncer) => (
                  <div key={bouncer.id} className="rounded-lg p-6 transition-all duration-300 hover:shadow-lg hover:scale-102" style={{backgroundColor: '#FFFFFF', boxShadow: '0 4px 6px -1px rgba(0, 0, 0, 0.1)'}}>
                    <div className="flex items-center space-x-4 mb-4">
                      <div className="p-3 rounded-full" style={{backgroundColor: '#2563EB'}}>
                        <span className="text-white font-bold text-lg">
                          {bouncer.firstName[0]}{bouncer.lastName[0]}
                        </span>
                      </div>
                      <div>
                        <h4 className="font-bold text-lg" style={{color: '#1E293B'}}>
                          {bouncer.firstName} {bouncer.lastName}
                        </h4>
                        <div className="flex items-center space-x-2">
                          <Star className="w-4 h-4 text-yellow-400" />
                          <span className="font-medium" style={{color: '#475569'}}>{bouncer.rating}</span>
                          <span className="text-green-600 text-sm font-medium">Available</span>
                        </div>
                      </div>
                    </div>

                    <div className="space-y-2 mb-4" style={{color: '#475569'}}>
                      <p className="text-sm">{bouncer.experience} experience</p>
                      <p className="text-sm">${bouncer.hourlyRate}/hour</p>
                      <p className="text-sm">{bouncer.location}</p>
                      <p className="text-sm">{bouncer.completedJobs} completed jobs</p>
                    </div>

                    <p className="text-sm mb-4" style={{color: '#475569'}}>{bouncer.bio}</p>

                    <div className="flex flex-wrap gap-2 mb-4">
                      {bouncer.specialties.slice(0, 3).map((specialty, idx) => (
                        <span
                          key={idx}
                          className="px-2 py-1 text-xs rounded-full"
                          style={{backgroundColor: '#F1F5F9', color: '#475569'}}
                        >
                          {specialty}
                        </span>
                      ))}
                    </div>

                    <button
                      onClick={() => {
                        setSelectedBouncers([bouncer]);
                        setBookingType('individual');
                        setShowStartBooking(true);
                      }}
                      className="w-full px-4 py-2 rounded-lg font-medium transition-all duration-200 hover:shadow-md hover:scale-105"
                      style={{backgroundColor: '#2563EB', color: '#FFFFFF'}}
                      onMouseEnter={(e) => e.target.style.backgroundColor = '#1D4ED8'}
                      onMouseLeave={(e) => e.target.style.backgroundColor = '#2563EB'}
                    >
                      Select Bouncer
                    </button>
                  </div>
                ))}
              </div>
            )}
          </div>

          {/* Recent Posted Requests */}
          {bookingRequests.length > 0 && (
            <div className="p-6 rounded-lg shadow-lg" style={{backgroundColor: '#FFFFFF'}}>
              <h3 className="text-xl font-bold mb-6" style={{color: '#1E293B'}}>Your Posted Requests</h3>
              <div className="space-y-4">
                {bookingRequests.slice(-3).reverse().map((request) => (
                  <div key={request.id} className="rounded-lg p-4 transition-all duration-300 hover:shadow-lg" style={{backgroundColor: '#F8FAFC', border: '1px solid #E5E7EB'}}>
                    <div className="flex items-center justify-between">
                      <div className="flex-1">
                        <h4 className="font-bold" style={{color: '#1E293B'}}>{request.eventName}</h4>
                        <p style={{color: '#475569'}}>{request.date} • {request.time}</p>
                        <p className="text-sm" style={{color: '#475569'}}>{request.location}</p>
                        <p className="text-sm" style={{color: '#475569'}}>Budget: ${request.price}</p>
                        {request.description && (
                          <p className="text-sm mt-1" style={{color: '#475569'}}>{request.description}</p>
                        )}
                      </div>
                      <div className="text-right">
                        <span className={`px-3 py-1 rounded-full text-xs font-medium ${
                          request.status === 'pending' ? 'bg-yellow-100 text-yellow-800' :
                          request.status === 'accepted' ? 'bg-green-100 text-green-800' :
                          'bg-gray-100 text-gray-800'
                        }`}>
                          {request.status.charAt(0).toUpperCase() + request.status.slice(1)}
                        </span>
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>
      );
    }

    return (
      <div className="p-4 md:p-6 lg:p-8">
        <h2 className="text-3xl font-bold mb-4" style={{color: '#1E293B'}}>
          {activeTab.charAt(0).toUpperCase() + activeTab.slice(1)}
        </h2>
        <div className="p-8 rounded-lg shadow-lg" style={{backgroundColor: '#FFFFFF'}}>
          <p style={{color: '#1E293B'}}>This section is under development.</p>
        </div>
      </div>
    );
  };

  // Form validation - using individual state variables
  const validateWantBouncerForm = () => {
    const newErrors: {[key: string]: string} = {};

    if (!eventName.trim()) newErrors.eventName = 'Event name is required';
    if (!location.trim()) newErrors.location = 'Location is required';
    if (!date) newErrors.date = 'Date is required';
    if (!time) newErrors.time = 'Time is required';
    if (!price || isNaN(Number(price))) {
      newErrors.price = 'Valid price is required';
    }

    setErrors(newErrors);
    return Object.keys(newErrors).length === 0;
  };

  // Handle Want Bouncer form submission
  const handleWantBouncerSubmit = async (e: React.FormEvent) => {
    e.preventDefault();

    if (!validateWantBouncerForm()) return;

    setIsSubmitting(true);
    setSubmitError('');

    try {
      // Get JWT token from localStorage
      const token = localStorage.getItem('access_token');
      if (!token) {
        throw new Error('Authentication required. Please log in again.');
      }

      // Submit to backend API
      const response = await axios.post('/api/bookings/', {
        eventName: eventName,
        location: location,
        date: date,
        time: time,
        price: Number(price),
        description: description
      }, {
        headers: {
          'Authorization': `Bearer ${token}`,
          'Content-Type': 'application/json'
        }
      });

      if (response.status === 200 || response.status === 201) {
        // Also update local context for immediate UI updates
        await createBookingRequest({
          eventName: eventName,
          location: location,
          date: date,
          time: time,
          price: Number(price),
          userId: user?.id || '',
          description: description
        });

        // Reset form fields
        setEventName('');
        setLocation('');
        setDate('');
        setTime('');
        setPrice('');
        setDescription('');
        setShowWantBouncerForm(false);
        setErrors({});
        setSubmitError('');

        // Show success message
        alert('Bouncer request posted successfully! Redirecting to browse available bouncers...');

        // Automatically redirect to Book Security tab to see available bouncers
        setActiveTab('book');
      }
    } catch (error: any) {
      console.error('Error creating booking request:', error);

      // Handle different types of errors
      if (error.response?.status === 401) {
        setSubmitError('Authentication failed. Please log in again.');
      } else if (error.response?.status === 400) {
        setSubmitError(error.response.data?.detail || 'Invalid form data. Please check your inputs.');
      } else if (error.response?.status === 500) {
        setSubmitError('Server error. Please try again later.');
      } else if (error.message) {
        setSubmitError(error.message);
      } else {
        setSubmitError('Failed to post request. Please try again.');
      }
    } finally {
      setIsSubmitting(false);
    }
  };

  // Handle bouncer selection
  const handleBouncerSelection = (bouncer: Bouncer) => {
    if (bookingType === 'individual') {
      setSelectedBouncers([bouncer]);
    } else if (bookingType === 'group') {
      const isSelected = selectedBouncers.some(b => b.id === bouncer.id);
      if (isSelected) {
        setSelectedBouncers(prev => prev.filter(b => b.id !== bouncer.id));
      } else {
        setSelectedBouncers(prev => [...prev, bouncer]);
      }
    }
  };

  // Handle booking confirmation
  const handleBookingConfirm = async () => {
    if (selectedBouncers.length === 0) {
      alert('Please select at least one bouncer');
      return;
    }

    try {
      await makeBooking({
        type: bookingType!,
        selectedBouncers
      });

      // Reset selection and close modal
      setSelectedBouncers([]);
      setShowStartBooking(false);
      setBookingType(null);

      alert('Booking confirmed successfully!');
    } catch (error) {
      console.error('Error making booking:', error);
      alert('Failed to confirm booking. Please try again.');
    }
  };

  // Want Bouncer Modal
  const WantBouncerModal = () => (
    <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 p-4">
      <div className="bg-white rounded-lg max-w-md w-full max-h-[90vh] overflow-y-auto shadow-xl">
        <div className="p-6">
          <div className="flex items-center justify-between mb-6">
            <h2 className="text-2xl font-bold" style={{color: '#1E293B'}}>Want Bouncer</h2>
            <button
              onClick={() => setShowWantBouncerForm(false)}
              className="w-8 h-8 rounded-full text-xl transition-all duration-200 hover:shadow-md hover:scale-110"
              style={{color: '#DC2626', backgroundColor: 'transparent'}}
              onMouseEnter={(e) => {
                e.target.style.backgroundColor = '#FEE2E2';
                e.target.style.color = '#B91C1C';
              }}
              onMouseLeave={(e) => {
                e.target.style.backgroundColor = 'transparent';
                e.target.style.color = '#DC2626';
              }}
            >
              ×
            </button>
          </div>

          <form onSubmit={handleWantBouncerSubmit} className="space-y-4">
            <div key="eventName">
              <label className="block text-sm font-medium mb-1" style={{color: '#1E293B'}}>
                Event Name *
              </label>
              <input
                id="want-bouncer-event-name"
                type="text"
                value={eventName}
                onChange={(e) => setEventName(e.target.value)}
                className={`w-full px-3 py-2 border rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500 ${errors.eventName ? 'border-red-500' : 'border-gray-300'}`}
                placeholder="Wedding, Birthday Party, Corporate Event..."
                autoComplete="off"
              />
              {errors.eventName && <p className="text-red-500 text-sm mt-1">{errors.eventName}</p>}
            </div>

            <div key="location">
              <label className="block text-sm font-medium mb-1" style={{color: '#1E293B'}}>
                Location *
              </label>
              <input
                id="want-bouncer-location"
                type="text"
                value={location}
                onChange={(e) => setLocation(e.target.value)}
                className={`w-full px-3 py-2 border rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500 ${errors.location ? 'border-red-500' : 'border-gray-300'}`}
                placeholder="Venue address or location"
                autoComplete="off"
              />
              {errors.location && <p className="text-red-500 text-sm mt-1">{errors.location}</p>}
            </div>

            <div className="grid grid-cols-2 gap-4">
              <div key="date">
                <label className="block text-sm font-medium mb-1" style={{color: '#1E293B'}}>
                  Date *
                </label>
                <input
                  id="want-bouncer-date"
                  type="date"
                  value={date}
                  onChange={(e) => setDate(e.target.value)}
                  className={`w-full px-3 py-2 border rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500 ${errors.date ? 'border-red-500' : 'border-gray-300'}`}
                />
                {errors.date && <p className="text-red-500 text-sm mt-1">{errors.date}</p>}
              </div>

              <div key="time">
                <label className="block text-sm font-medium mb-1" style={{color: '#1E293B'}}>
                  Time *
                </label>
                <input
                  id="want-bouncer-time"
                  type="time"
                  value={time}
                  onChange={(e) => setTime(e.target.value)}
                  className={`w-full px-3 py-2 border rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500 ${errors.time ? 'border-red-500' : 'border-gray-300'}`}
                />
                {errors.time && <p className="text-red-500 text-sm mt-1">{errors.time}</p>}
              </div>
            </div>

            <div key="price">
              <label className="block text-sm font-medium mb-1" style={{color: '#1E293B'}}>
                Budget ($) *
              </label>
              <input
                id="want-bouncer-price"
                type="number"
                min="0"
                step="0.01"
                value={price}
                onChange={(e) => setPrice(e.target.value)}
                className={`w-full px-3 py-2 border rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500 ${errors.price ? 'border-red-500' : 'border-gray-300'}`}
                placeholder="Enter your budget"
                autoComplete="off"
              />
              {errors.price && <p className="text-red-500 text-sm mt-1">{errors.price}</p>}
            </div>

            <div key="description">
              <label className="block text-sm font-medium mb-1" style={{color: '#1E293B'}}>
                Additional Details
              </label>
              <textarea
                id="want-bouncer-description"
                rows={3}
                value={description}
                onChange={(e) => setDescription(e.target.value)}
                className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
                placeholder="Any specific requirements or details..."
                autoComplete="off"
              />
            </div>

            {submitError && (
              <div className="p-3 rounded-lg bg-red-50 border border-red-200">
                <p className="text-red-700 text-sm">{submitError}</p>
              </div>
            )}

            <div className="flex space-x-3 pt-4">
              <button
                type="button"
                onClick={() => setShowWantBouncerForm(false)}
                className="flex-1 px-4 py-2 rounded-lg transition-all duration-200 hover:shadow-lg hover:scale-105 border"
                style={{backgroundColor: '#FFFFFF', color: '#1E293B', borderColor: '#E5E7EB'}}
                onMouseEnter={(e) => e.target.style.backgroundColor = '#F8FAFC'}
                onMouseLeave={(e) => e.target.style.backgroundColor = '#FFFFFF'}
              >
                Cancel
              </button>
              <button
                type="submit"
                disabled={isSubmitting}
                className="flex-1 px-4 py-2 rounded-lg transition-all duration-200 hover:shadow-lg hover:scale-105 disabled:opacity-50"
                style={{backgroundColor: isSubmitting ? '#9CA3AF' : '#2563EB', color: '#FFFFFF'}}
                onMouseEnter={(e) => !isSubmitting && (e.target.style.backgroundColor = '#1D4ED8')}
                onMouseLeave={(e) => !isSubmitting && (e.target.style.backgroundColor = '#2563EB')}
              >
                {isSubmitting ? 'Posting...' : 'Post Request'}
              </button>
            </div>
          </form>
        </div>
      </div>
    </div>
  );

  // Start Booking Modal
  const StartBookingModal = () => {
    const availableBouncers = getAvailableBouncers();

    return (
      <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 p-4">
        <div className="bg-white rounded-lg max-w-4xl w-full max-h-[90vh] overflow-y-auto shadow-xl">
          <div className="p-6">
            <div className="flex items-center justify-between mb-6">
              <h2 className="text-2xl font-bold" style={{color: '#1E293B'}}>Start Booking</h2>
              <button
                onClick={() => {
                  setShowStartBooking(false);
                  setBookingType(null);
                  setSelectedBouncers([]);
                }}
                className="w-8 h-8 rounded-full text-xl transition-all duration-200 hover:shadow-md hover:scale-110"
                style={{color: '#DC2626', backgroundColor: 'transparent'}}
                onMouseEnter={(e) => {
                  e.target.style.backgroundColor = '#FEE2E2';
                  e.target.style.color = '#B91C1C';
                }}
                onMouseLeave={(e) => {
                  e.target.style.backgroundColor = 'transparent';
                  e.target.style.color = '#DC2626';
                }}
              >
                ×
              </button>
            </div>

            {!bookingType ? (
              <div className="space-y-6">
                <p className="text-gray-600 mb-6">Choose your booking type:</p>
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  <button
                    onClick={() => setBookingType('individual')}
                    className="p-6 rounded-lg text-left transition-all duration-300 hover:shadow-lg hover:scale-105 shadow-md"
                    style={{backgroundColor: '#FFFFFF', border: '1px solid #E5E7EB'}}
                    onMouseEnter={(e) => {
                      e.currentTarget.style.border = '2px solid #2563EB';
                      e.currentTarget.style.backgroundColor = '#EBF4FF';
                    }}
                    onMouseLeave={(e) => {
                      e.currentTarget.style.border = '1px solid #E5E7EB';
                      e.currentTarget.style.backgroundColor = '#FFFFFF';
                    }}
                  >
                    <div className="flex items-center space-x-3 mb-2">
                      <User className="w-6 h-6" style={{color: '#2563EB'}} />
                      <h3 className="text-lg font-semibold" style={{color: '#1E293B'}}>Individual Bouncer</h3>
                    </div>
                    <p style={{color: '#475569'}}>Select one professional for your event</p>
                  </button>

                  <button
                    onClick={() => setBookingType('group')}
                    className="p-6 rounded-lg text-left transition-all duration-300 hover:shadow-lg hover:scale-105 shadow-md"
                    style={{backgroundColor: '#FFFFFF', border: '1px solid #E5E7EB'}}
                    onMouseEnter={(e) => {
                      e.currentTarget.style.border = '2px solid #2563EB';
                      e.currentTarget.style.backgroundColor = '#EBF4FF';
                    }}
                    onMouseLeave={(e) => {
                      e.currentTarget.style.border = '1px solid #E5E7EB';
                      e.currentTarget.style.backgroundColor = '#FFFFFF';
                    }}
                  >
                    <div className="flex items-center space-x-3 mb-2">
                      <span className="text-2xl">👥</span>
                      <h3 className="text-lg font-semibold" style={{color: '#1E293B'}}>Group Booking</h3>
                    </div>
                    <p style={{color: '#475569'}}>Select multiple professionals for your event</p>
                  </button>
                </div>
              </div>
            ) : (
              <div className="space-y-6">
                <div className="flex items-center justify-between">
                  <h3 className="text-lg font-semibold" style={{color: '#1E293B'}}>
                    {bookingType === 'individual' ? 'Select Individual Bouncer' : 'Select Group of Bouncers'}
                  </h3>
                  <button
                    onClick={() => {
                      setBookingType(null);
                      setSelectedBouncers([]);
                    }}
                    className="px-3 py-1 rounded-lg text-sm transition-all duration-200 hover:shadow-md hover:scale-105"
                    style={{color: '#2563EB', backgroundColor: 'transparent'}}
                    onMouseEnter={(e) => {
                      e.target.style.backgroundColor = '#EBF4FF';
                      e.target.style.color = '#1D4ED8';
                    }}
                    onMouseLeave={(e) => {
                      e.target.style.backgroundColor = 'transparent';
                      e.target.style.color = '#2563EB';
                    }}
                  >
                    ← Back to selection
                  </button>
                </div>

                {availableBouncers.length === 0 ? (
                  <div className="text-center py-8">
                    <Users className="w-12 h-12 text-gray-400 mx-auto mb-4" />
                    <h3 className="text-lg font-semibold mb-2" style={{color: '#1E293B'}}>No Bouncers Available</h3>
                    <p style={{color: '#475569'}}>All professionals are currently busy. Please try again later.</p>
                  </div>
                ) : (
                  <>
                    <div className="grid gap-4">
                      {availableBouncers.map((bouncer) => (
                        <div
                          key={bouncer.id}
                          className={`p-4 rounded-lg cursor-pointer transition-all duration-300 ${
                            selectedBouncers.some(b => b.id === bouncer.id)
                              ? 'shadow-lg hover:shadow-xl'
                              : 'shadow-md hover:shadow-lg hover:scale-102'
                          }`}
                          style={{
                            backgroundColor: selectedBouncers.some(b => b.id === bouncer.id) ? '#EBF4FF' : '#FFFFFF',
                            border: selectedBouncers.some(b => b.id === bouncer.id) ? '2px solid #2563EB' : '1px solid #E5E7EB'
                          }}
                          onClick={() => handleBouncerSelection(bouncer)}
                        >
                          <div className="flex items-center justify-between">
                            <div className="flex items-center space-x-4">
                              <div className="p-3 rounded-full" style={{backgroundColor: '#2563EB'}}>
                                <span className="text-white font-bold">
                                  {bouncer.firstName[0]}{bouncer.lastName[0]}
                                </span>
                              </div>
                              <div>
                                <h4 className="font-semibold" style={{color: '#1E293B'}}>
                                  {bouncer.firstName} {bouncer.lastName}
                                </h4>
                                <div className="flex items-center space-x-4 text-sm" style={{color: '#475569'}}>
                                  <span className="flex items-center space-x-1">
                                    <Star className="w-4 h-4 text-yellow-400" />
                                    <span>{bouncer.rating}</span>
                                  </span>
                                  <span>{bouncer.experience} experience</span>
                                  <span>${bouncer.hourlyRate}/hr</span>
                                </div>
                                <p className="text-sm mt-1" style={{color: '#475569'}}>{bouncer.bio}</p>
                              </div>
                            </div>
                            <div className="text-right">
                              <div className="flex flex-wrap gap-1 mb-2">
                                {bouncer.specialties.slice(0, 2).map((specialty, idx) => (
                                  <span
                                    key={idx}
                                    className="px-2 py-1 text-xs rounded-full"
                                    style={{backgroundColor: '#F1F5F9', color: '#475569'}}
                                  >
                                    {specialty}
                                  </span>
                                ))}
                              </div>
                              <span className="text-green-600 text-sm font-medium">Available</span>
                            </div>
                          </div>
                        </div>
                      ))}
                    </div>

                    {selectedBouncers.length > 0 && (
                      <div className="border-t pt-4">
                        <div className="flex items-center justify-between">
                          <div>
                            <p className="font-semibold" style={{color: '#1E293B'}}>
                              Selected: {selectedBouncers.length} bouncer(s)
                            </p>
                            <p className="text-sm" style={{color: '#475569'}}>
                              Total: ${selectedBouncers.reduce((sum, b) => sum + b.hourlyRate, 0)}/hr
                            </p>
                          </div>
                          <button
                            onClick={handleBookingConfirm}
                            className="px-6 py-2 rounded-lg transition-all duration-200 hover:shadow-lg hover:scale-105"
                            style={{backgroundColor: '#2563EB', color: '#FFFFFF'}}
                            onMouseEnter={(e) => e.target.style.backgroundColor = '#1D4ED8'}
                            onMouseLeave={(e) => e.target.style.backgroundColor = '#2563EB'}
                          >
                            Confirm Booking
                          </button>
                        </div>
                      </div>
                    )}
                  </>
                )}
              </div>
            )}
          </div>
        </div>
      </div>
    );
  };

  return (
    <div className="min-h-screen flex" style={{
      backgroundColor: colors.background
    }}>
      <Sidebar />
      <div className="flex-1 overflow-x-auto">
        <MainContent />
      </div>

      {/* Modals */}
      {showWantBouncerForm && <WantBouncerModal />}
      {showStartBooking && <StartBookingModal />}
    </div>
  );
};

export default UserDashboard;