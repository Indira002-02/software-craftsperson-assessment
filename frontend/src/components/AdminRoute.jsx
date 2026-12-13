import React from 'react';
import { Navigate } from 'react-router-dom';

export default function AdminRoute({ user, children }) {
  if (!user) {
    return <Navigate to="/login" replace />;
  }
  if (user.role !== 'admin') {
    return (
      <div className="max-w-4xl mx-auto mt-16 p-8 bg-red-50 border border-red-200 rounded-2xl text-center shadow-sm">
        <h2 className="text-2xl font-bold text-red-700 mb-2">403 - Access Denied</h2>
        <p className="text-red-600 mb-6">
          This area is restricted to administrators only.
        </p>
        <a
          href="/"
          className="bg-indigo-600 text-white px-5 py-2.5 rounded-lg font-semibold hover:bg-indigo-700 transition"
        >
          Return to Home Page
        </a>
      </div>
    );
  }
  return children;
}
