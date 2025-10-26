import React, { useState, useEffect } from 'react';
import axios from 'axios';

interface Bouncer {
  id: string;
  firstName: string;
  lastName: string;
  email: string;
  employeeId: string;
  department: string;
  position: string;
  hireDate: string;
  skills: string[];
  certifications: Record<string, any>;
  workSchedule: Record<string, any>;
  performanceRating?: number;
  isOnDuty: boolean;
  createdAt: string;
}

interface BouncerDataProps {
  onBouncerSelect?: (bouncer: Bouncer) => void;
}

const BouncerData: React.FC<BouncerDataProps> = ({ onBouncerSelect }) => {
  const [bouncers, setBouncers] = useState<Bouncer[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string>('');
  const [selectedBouncer, setSelectedBouncer] = useState<Bouncer | null>(null);

  useEffect(() => {
    fetchBouncers();
  }, []);

  const fetchBouncers = async () => {
    try {
      setLoading(true);
      setError('');

      const token = localStorage.getItem('access_token');
      if (!token) {
        setError('Authentication required');
        return;
      }

      const response = await axios.get('/api/bouncers', {
        headers: {
          'Authorization': `Bearer ${token}`
        }
      });

      setBouncers(response.data.bouncers || []);
    } catch (err: any) {
      console.error('Error fetching bouncers:', err);
      setError(err.response?.data?.detail || 'Failed to load bouncer data');
    } finally {
      setLoading(false);
    }
  };

  const handleBouncerClick = (bouncer: Bouncer) => {
    setSelectedBouncer(bouncer);
    if (onBouncerSelect) {
      onBouncerSelect(bouncer);
    }
  };

  const getRatingColor = (rating?: number) => {
    if (!rating) return 'bg-gray-200';
    if (rating >= 4.5) return 'bg-green-500';
    if (rating >= 4.0) return 'bg-blue-500';
    if (rating >= 3.5) return 'bg-yellow-500';
    return 'bg-red-500';
  };

  const getRatingText = (rating?: number) => {
    if (!rating) return 'No Rating';
    return rating.toFixed(1);
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center p-8">
        <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-indigo-600"></div>
        <span className="ml-2 text-gray-600">Loading bouncer data...</span>
      </div>
    );
  }

  if (error) {
    return (
      <div className="bg-red-50 border border-red-200 rounded-lg p-4">
        <div className="flex items-center">
          <svg className="w-5 h-5 text-red-500 mr-2" fill="currentColor" viewBox="0 0 20 20">
            <path fillRule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zM8.707 7.293a1 1 0 00-1.414 1.414L8.586 10l-1.293 1.293a1 1 0 101.414 1.414L10 11.414l1.293 1.293a1 1 0 001.414-1.414L11.414 10l1.293-1.293a1 1 0 00-1.414-1.414L10 8.586 8.707 7.293z" clipRule="evenodd" />
          </svg>
          <span className="text-red-700">{error}</span>
        </div>
        <button
          onClick={fetchBouncers}
          className="mt-3 px-4 py-2 bg-red-600 text-white rounded-lg hover:bg-red-700 transition-colors"
        >
          Retry
        </button>
      </div>
    );
  }

  return (
    <div className="max-w-6xl mx-auto p-6">
      <div className="mb-6">
        <h2 className="text-2xl font-bold text-gray-900 mb-2">Available Bouncers</h2>
        <p className="text-gray-600">Professional security personnel ready to assist with your events</p>
      </div>

      {bouncers.length === 0 ? (
        <div className="bg-gray-50 rounded-lg p-8 text-center">
          <svg className="w-12 h-12 text-gray-400 mx-auto mb-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 4.354a4 4 0 110 5.292M15 21H3v-1a6 6 0 0112 0v1zm0 0h6v-1a6 6 0 00-9-5.197M13 7a4 4 0 11-8 0 4 4 0 018 0z" />
          </svg>
          <p className="text-gray-500">No bouncers available at the moment</p>
        </div>
      ) : (
        <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-3">
          {bouncers.map((bouncer) => (
            <div
              key={bouncer.id}
              onClick={() => handleBouncerClick(bouncer)}
              className={`bg-white rounded-lg shadow-md hover:shadow-lg transition-shadow cursor-pointer border-2 ${
                selectedBouncer?.id === bouncer.id ? 'border-indigo-500' : 'border-transparent'
              }`}
            >
              <div className="p-6">
                {/* Header */}
                <div className="flex items-start justify-between mb-4">
                  <div>
                    <h3 className="text-lg font-semibold text-gray-900">
                      {bouncer.firstName} {bouncer.lastName}
                    </h3>
                    <p className="text-sm text-gray-600">{bouncer.position}</p>
                    <p className="text-xs text-gray-500">{bouncer.employeeId}</p>
                  </div>
                  <div className="flex flex-col items-end">
                    <div className={`w-3 h-3 rounded-full ${bouncer.isOnDuty ? 'bg-green-500' : 'bg-gray-300'}`}></div>
                    <span className={`text-xs mt-1 ${bouncer.isOnDuty ? 'text-green-600' : 'text-gray-500'}`}>
                      {bouncer.isOnDuty ? 'On Duty' : 'Off Duty'}
                    </span>
                  </div>
                </div>

                {/* Rating */}
                <div className="flex items-center mb-4">
                  <span className="text-sm font-medium text-gray-700 mr-2">Rating:</span>
                  <div className="flex items-center">
                    <div className={`w-20 h-2 rounded-full ${getRatingColor(bouncer.performanceRating)}`}></div>
                    <span className="ml-2 text-sm text-gray-600">{getRatingText(bouncer.performanceRating)}</span>
                  </div>
                </div>

                {/* Department */}
                <div className="mb-4">
                  <span className="text-sm font-medium text-gray-700">Department:</span>
                  <span className="ml-2 text-sm text-gray-600">{bouncer.department}</span>
                </div>

                {/* Skills */}
                <div className="mb-4">
                  <span className="text-sm font-medium text-gray-700 block mb-2">Skills:</span>
                  <div className="flex flex-wrap gap-1">
                    {bouncer.skills.slice(0, 3).map((skill, index) => (
                      <span
                        key={index}
                        className="px-2 py-1 bg-indigo-100 text-indigo-700 text-xs rounded-full"
                      >
                        {skill.trim()}
                      </span>
                    ))}
                    {bouncer.skills.length > 3 && (
                      <span className="px-2 py-1 bg-gray-100 text-gray-600 text-xs rounded-full">
                        +{bouncer.skills.length - 3} more
                      </span>
                    )}
                  </div>
                </div>

                {/* Certifications */}
                {bouncer.certifications && Object.keys(bouncer.certifications).length > 0 && (
                  <div className="mb-4">
                    <span className="text-sm font-medium text-gray-700 block mb-2">Certifications:</span>
                    <div className="flex flex-wrap gap-1">
                      {Object.entries(bouncer.certifications)
                        .slice(0, 2)
                        .map(([cert, value]) => (
                          <span
                            key={cert}
                            className="px-2 py-1 bg-green-100 text-green-700 text-xs rounded-full"
                          >
                            {cert.replace('_', ' ').replace(/\b\w/g, l => l.toUpperCase())}
                          </span>
                        ))}
                    </div>
                  </div>
                )}

                {/* Hire Date */}
                <div className="text-xs text-gray-500">
                  Hired: {new Date(bouncer.hireDate).toLocaleDateString()}
                </div>
              </div>
            </div>
          ))}
        </div>
      )}

      {/* Selected Bouncer Details */}
      {selectedBouncer && (
        <div className="mt-8 bg-indigo-50 border border-indigo-200 rounded-lg p-6">
          <h3 className="text-lg font-semibold text-indigo-900 mb-4">
            Selected Bouncer Details
          </h3>
          <div className="grid md:grid-cols-2 gap-4">
            <div>
              <h4 className="font-medium text-gray-900 mb-2">Contact Information</h4>
              <p className="text-sm text-gray-600">
                <span className="font-medium">Email:</span> {selectedBouncer.email}
              </p>
              <p className="text-sm text-gray-600">
                <span className="font-medium">Employee ID:</span> {selectedBouncer.employeeId}
              </p>
            </div>
            <div>
              <h4 className="font-medium text-gray-900 mb-2">Work Information</h4>
              <p className="text-sm text-gray-600">
                <span className="font-medium">Department:</span> {selectedBouncer.department}
              </p>
              <p className="text-sm text-gray-600">
                <span className="font-medium">Position:</span> {selectedBouncer.position}
              </p>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default BouncerData;