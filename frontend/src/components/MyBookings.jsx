import React, { useState, useEffect } from 'react';
import { Link, useNavigate } from 'react-router-dom';

export default function MyBookings({ user }) {
  const navigate = useNavigate();
  const [bookings, setBookings] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    if (!user) {
      navigate('/login');
      return;
    }
    fetchUserBookings();
  }, [user]);

  const fetchUserBookings = async () => {
    const token = localStorage.getItem('token');
    if (!token) {
      navigate('/login');
      return;
    }

    try {
      setLoading(true);
      setError('');

      // Specification Endpoint: GET /api/bookings/me
      let res = await fetch('http://localhost:8000/api/bookings/me', {
        headers: {
          'Content-Type': 'application/json',
          Authorization: `Bearer ${token}`,
        },
      });

      // Fallback endpoint checks if /api/bookings/me fails
      if (!res.ok) {
        res = await fetch('http://localhost:8000/api/bookings/my-bookings', {
          headers: {
            'Content-Type': 'application/json',
            Authorization: `Bearer ${token}`,
          },
        });
      }

      if (!res.ok) {
        res = await fetch('http://localhost:8000/api/bookings', {
          headers: {
            'Content-Type': 'application/json',
            Authorization: `Bearer ${token}`,
          },
        });
      }

      if (res.ok) {
        const data = await res.json();
        if (Array.isArray(data)) {
          setBookings(data);
        } else if (data && Array.isArray(data.bookings)) {
          setBookings(data.bookings);
        } else if (data && Array.isArray(data.data)) {
          setBookings(data.data);
        } else {
          setBookings([]);
        }
      } else {
        const errData = await res.json().catch(() => ({}));
        setError(errData.detail || 'Failed to load your reservations.');
      }
    } catch (err) {
      setError('Backend connection error.');
    } finally {
      setLoading(false);
    }
  };

  if (!user) return null;

  return (
    <div className="max-w-5xl mx-auto px-4 py-8">
      <h1 className="text-3xl font-extrabold text-gray-900 mb-2">🎟️ My Reserved Bookings</h1>
      <p className="text-gray-500 text-sm mb-8">View your active event tickets and reservations.</p>

      {loading ? (
        <div className="text-center py-12">
          <div className="inline-block animate-spin rounded-full h-8 w-8 border-4 border-indigo-600 border-t-transparent"></div>
          <p className="mt-2 text-gray-400 text-xs font-medium">Loading your reservations...</p>
        </div>
      ) : error ? (
        <div className="p-4 bg-red-50 border border-red-200 text-red-600 rounded-lg text-sm">{error}</div>
      ) : !bookings || bookings.length === 0 ? (
        <div className="bg-white p-12 text-center rounded-2xl border border-gray-200 shadow-sm">
          <span className="text-4xl mb-2 block">🎫</span>
          <h3 className="text-lg font-bold text-gray-800">No active bookings yet</h3>
          <p className="text-sm text-gray-500 mt-1 mb-6">Explore upcoming shows and reserve your seats!</p>
          <Link
            to="/"
            className="bg-indigo-600 hover:bg-indigo-700 text-white font-bold px-5 py-2.5 rounded-lg text-sm transition shadow"
          >
            Explore Events
          </Link>
        </div>
      ) : (
        <div className="space-y-4">
          {bookings.map((b, idx) => {
            const ticketCount = b.tickets ?? b.quantity ?? 1;
            const eventTitle =
              b.event?.title || b.event_title || b.event_name || `Event #${b.event_id || b.id || idx + 1}`;
            const totalPrice =
              b.total_price ??
              b.total_cost ??
              (b.event?.ticket_price ? b.event.ticket_price * ticketCount : null);
            const bookingRef = b.booking_code || b.id || idx + 1;
            const status = b.status || 'confirmed';

            return (
              <div
                key={b.id || idx}
                className="bg-white p-6 rounded-2xl shadow-sm border border-gray-100 flex flex-col md:flex-row justify-between items-start md:items-center gap-4"
              >
                <div>
                  <span className="bg-indigo-50 text-indigo-700 text-xs font-bold px-2.5 py-1 rounded-full uppercase">
                    Booking #{bookingRef}
                  </span>
                  <h3 className="text-xl font-bold text-gray-900 mt-2">{eventTitle}</h3>
                  <p className="text-xs text-gray-500 mt-1">
                    Tickets: <span className="font-bold text-gray-800">{ticketCount}</span>
                    {totalPrice !== null && (
                      <>
                        {' '}| Total Paid:{' '}
                        <span className="font-bold text-indigo-600">${Number(totalPrice).toFixed(2)}</span>
                      </>
                    )}
                  </p>
                </div>

                <div className="text-right">
                  <span
                    className={`inline-block text-xs font-bold px-3 py-1.5 rounded-lg ${
                      status === 'cancelled'
                        ? 'bg-red-100 text-red-800'
                        : 'bg-emerald-100 text-emerald-800'
                    }`}
                  >
                    {status === 'cancelled' ? 'Cancelled' : 'Confirmed ✓'}
                  </span>
                </div>
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
}
