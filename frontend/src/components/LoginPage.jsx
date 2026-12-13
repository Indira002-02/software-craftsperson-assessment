import React, { useState } from 'react';
import { useNavigate, Link } from 'react-router-dom';

export default function LoginPage({ onLogin }) {
  const navigate = useNavigate();
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    setLoading(true);

    try {
      // 1. Attempt standard JSON authentication request
      let res = await fetch('http://localhost:8000/api/auth/login', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ email, password, username: email }),
      });

      // 2. Fallback to Form Data if backend uses standard OAuth2 Password specification
      if (!res.ok && (res.status === 422 || res.status === 400 || res.status === 404)) {
        const formData = new URLSearchParams();
        formData.append('username', email);
        formData.append('password', password);

        const formRes = await fetch('http://localhost:8000/api/auth/login', {
          method: 'POST',
          headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
          body: formData,
        });
        if (formRes.ok) {
          res = formRes;
        }
      }

      if (res.ok) {
        const data = await res.json();
        const token = data.access_token || data.token || data.jwt;
        
        // Construct user metadata object
        const userData = data.user || {
          email: email,
          full_name: email.split('@')[0],
          role: email.includes('admin') ? 'admin' : 'user',
        };

        if (token) {
          if (onLogin) {
            onLogin(userData, token);
          } else {
            localStorage.setItem('user', JSON.stringify(userData));
            localStorage.setItem('token', token);
          }
          navigate('/');
        } else {
          setError('Received invalid token from authentication server.');
        }
      } else {
        const errData = await res.json().catch(() => ({}));
        setError(errData.detail || 'Invalid email or password.');
      }
    } catch (err) {
      setError('Backend connection failed. Ensure Uvicorn is running on port 8000.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="max-w-md mx-auto my-16 p-8 bg-white rounded-2xl shadow-xl border border-gray-100">
      <div className="text-center mb-6">
        <span className="text-4xl">🎟️</span>
        <h2 className="text-2xl font-bold text-gray-900 mt-2">Sign In to EventTix</h2>
        <p className="text-sm text-gray-500 mt-1">Access your booked tickets & reservations</p>
      </div>

      {error && (
        <div className="mb-4 p-3 bg-red-50 border border-red-200 text-red-700 text-xs font-semibold rounded-lg">
          {error}
        </div>
      )}

      <form onSubmit={handleSubmit} className="space-y-4">
        <div>
          <label className="block text-xs font-bold text-gray-700 mb-1">Email Address</label>
          <input
            type="email"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            required
            className="w-full border border-gray-300 rounded-lg p-2.5 text-sm focus:ring-2 focus:ring-indigo-500 outline-none"
            placeholder="user@example.com"
          />
        </div>

        <div>
          <label className="block text-xs font-bold text-gray-700 mb-1">Password</label>
          <input
            type="password"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            required
            className="w-full border border-gray-300 rounded-lg p-2.5 text-sm focus:ring-2 focus:ring-indigo-500 outline-none"
            placeholder="••••••••"
          />
        </div>

        <button
          type="submit"
          disabled={loading}
          className="w-full bg-indigo-600 hover:bg-indigo-700 text-white font-bold py-3 rounded-lg text-sm transition shadow-md"
        >
          {loading ? 'Authenticating...' : 'Sign In'}
        </button>
      </form>

      <div className="mt-6 text-center text-xs text-gray-500">
        Don't have an account?{' '}
        <Link to="/register" className="text-indigo-600 font-bold hover:underline">
          Register here
        </Link>
      </div>
    </div>
  );
}
