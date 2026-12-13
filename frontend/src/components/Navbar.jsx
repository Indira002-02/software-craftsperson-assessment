import React from 'react';
import { Link, useNavigate } from 'react-router-dom';

export default function Navbar({ user, onLogout }) {
  const navigate = useNavigate();

  const handleLogoutClick = () => {
    if (onLogout) onLogout();
    navigate('/login');
  };

  const isAdmin = user && (user.role === 'admin' || user.is_admin);

  return (
    <nav className="bg-white border-b border-gray-100 shadow-sm sticky top-0 z-50">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 h-16 flex items-center justify-between">
        {/* Logo / Brand */}
        <Link to="/" className="flex items-center space-x-2">
          <span className="text-2xl">🎟️</span>
          <span className="font-extrabold text-xl text-gray-900 tracking-tight">
            EventTix
          </span>
        </Link>

        {/* Navigation Items */}
        <div className="flex items-center space-x-4">
          <Link
            to="/"
            className="text-sm font-semibold text-gray-600 hover:text-indigo-600 px-3 py-2 rounded-lg transition"
          >
            Explore Events
          </Link>

          {user ? (
            <>
              {/* Personal Reservations Link — Accessible to ALL signed-in accounts (including Admins) */}
              <Link
                to="/my-bookings"
                className="text-sm font-semibold text-gray-600 hover:text-indigo-600 px-3 py-2 rounded-lg transition"
              >
                My Bookings
              </Link>

              {/* Admin Panel Button — Visible exclusively for Admin accounts */}
              {isAdmin && (
                <Link
                  to="/admin"
                  className="bg-amber-500 hover:bg-amber-600 text-white text-xs font-bold px-3.5 py-2 rounded-lg transition shadow-sm flex items-center space-x-1"
                >
                  <span>⚡</span>
                  <span>Admin Panel</span>
                </Link>
              )}

              {/* User Badge & Logout Button */}
              <div className="flex items-center space-x-3 border-l border-gray-200 pl-4">
                <span className="text-xs font-bold text-gray-700 bg-gray-100 px-2.5 py-1 rounded-full">
                  {user.full_name || user.email} {isAdmin ? '(Admin)' : ''}
                </span>
                <button
                  onClick={handleLogoutClick}
                  className="text-xs font-semibold text-red-600 hover:text-red-700 hover:bg-red-50 px-2.5 py-1.5 rounded-lg transition"
                >
                  Sign Out
                </button>
              </div>
            </>
          ) : (
            <div className="flex items-center space-x-2">
              <Link
                to="/login"
                className="text-sm font-semibold text-gray-600 hover:text-indigo-600 px-3 py-2 rounded-lg transition"
              >
                Sign In
              </Link>
              <Link
                to="/register"
                className="bg-indigo-600 hover:bg-indigo-700 text-white text-sm font-bold px-4 py-2 rounded-lg transition shadow-sm"
              >
                Register
              </Link>
            </div>
          )}
        </div>
      </div>
    </nav>
  );
}