import React, { useState, useEffect } from 'react';
import { useParams, Link } from 'react-router-dom';
import API from '../services/api';

const image = (id) =>
  `https://images.unsplash.com/photo-${id}?auto=format&fit=crop&w=800&q=80`;

const CATEGORY_FALLBACK_IMAGES = {
  concert: image('1470225620780-dba8ba36b745'),
  conference: image('1505373877841-8d25f7d46678'),
  theatre: image('1507676184212-d03ab07a01bf'),
  sports: image('1517649763962-0c623266ddc0'),
};
const DEFAULT_IMAGE = image('1492684223066-81342ee5ff30');

// The backend stores UTC, so treat dates without a time zone as UTC
const toDate = (value) =>
  new Date(/(Z|[+-]\d\d:\d\d)$/.test(value) ? value : `${value}Z`);

function errorText(err, fallback) {
  if (!err.response) return 'Cannot connect to the backend server.';
  if (err.response.status === 401) return 'Please sign in to continue.';
  const detail = err.response.data?.detail;
  if (Array.isArray(detail)) return detail.map((d) => d.msg).join(', ');
  return detail || fallback;
}

export default function EventDetailPage({ user }) {
  const { id } = useParams();
  const [event, setEvent] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [quantity, setQuantity] = useState(1);
  const [bookingSuccess, setBookingSuccess] = useState('');
  const [bookingError, setBookingError] = useState('');
  const [submitting, setSubmitting] = useState(false);

  const fetchEventDetails = async () => {
    try {
      const res = await API.get(`/events/${id}`);
      setEvent(res.data);
      setError('');
    } catch (err) {
      setError(errorText(err, 'Failed to load the event.'));
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    setLoading(true);
    fetchEventDetails();
  }, [id, user]);

  const handleBooking = async (e) => {
    e.preventDefault();
    setBookingError('');
    setBookingSuccess('');
    setSubmitting(true);

    try {
      await API.post(`/events/${id}/book`, { tickets: Number(quantity) });
      setBookingSuccess(`🎉 Successfully booked ${quantity} ticket(s)!`);
      setQuantity(1);
      await fetchEventDetails();
    } catch (err) {
      setBookingError(errorText(err, 'Failed to complete booking.'));
    } finally {
      setSubmitting(false);
    }
  };

  if (loading) {
    return (
      <div className="max-w-4xl mx-auto px-4 py-16 text-center">
        <div className="inline-block animate-spin rounded-full h-10 w-10 border-4 border-indigo-600 border-t-transparent" />
        <p className="mt-3 text-gray-500 text-sm">Loading event details...</p>
      </div>
    );
  }

  if (error || !event) {
    return (
      <div className="max-w-4xl mx-auto px-4 py-16 text-center">
        <div className="bg-red-50 border border-red-200 rounded-2xl p-8">
          <h2 className="text-xl font-bold text-red-700 mb-2">{error || 'Event Not Found'}</h2>
          <Link to="/" className="text-indigo-600 font-semibold hover:underline text-sm">
            ← Back to All Events
          </Link>
        </div>
      </div>
    );
  }

  const eventDate = toDate(event.date_time);
  const started = eventDate <= new Date();
  const soldOut = event.available_seats < 1;
  const price = Number(event.ticket_price);
  const displayImage =
    event.image_url ||
    CATEGORY_FALLBACK_IMAGES[(event.category || '').toLowerCase()] ||
    DEFAULT_IMAGE;

  const details = [
    ['📍 Venue', event.venue],
    ['📅 Date & Time', eventDate.toLocaleString()],
    ['🎟️ Available Seats', `${event.available_seats} / ${event.total_seats}`],
    ['Ticket Price', `$${price.toFixed(2)}`],
  ];

  return (
    <div className="max-w-5xl mx-auto px-4 py-8">
      <Link to="/" className="inline-block text-sm font-semibold text-gray-600 hover:text-indigo-600 mb-6">
        ← Back to Explore Events
      </Link>

      <div className="bg-white rounded-2xl shadow-lg border border-gray-100 overflow-hidden grid grid-cols-1 md:grid-cols-2">
        <div className="relative h-72 md:h-full bg-gray-900">
          <img src={displayImage} alt={event.title} className="w-full h-full object-cover" />
          <span className="absolute top-4 left-4 bg-indigo-600 text-white text-xs font-bold px-3 py-1 rounded-full uppercase">
            {event.category}
          </span>
        </div>

        <div className="p-8">
          <h1 className="text-3xl font-extrabold text-gray-900 mb-3">{event.title}</h1>
          <p className="text-gray-600 text-sm mb-6">{event.description}</p>

          <dl className="space-y-3 border-y border-gray-100 py-4 mb-6 text-sm">
            {details.map(([label, value]) => (
              <div key={label} className="flex justify-between gap-4">
                <dt className="font-medium text-gray-600">{label}</dt>
                <dd className="font-semibold text-gray-900 text-right">{value}</dd>
              </div>
            ))}
          </dl>

          {bookingSuccess && (
            <p className="mb-4 p-3 bg-emerald-100 text-emerald-800 rounded-lg text-sm font-semibold">
              {bookingSuccess}
            </p>
          )}
          {bookingError && (
            <p role="alert" className="mb-4 p-3 bg-red-100 text-red-700 rounded-lg text-sm font-semibold">
              {bookingError}
            </p>
          )}

          {started || soldOut ? (
            <button disabled className="w-full bg-gray-300 text-gray-600 font-bold py-3.5 rounded-xl cursor-not-allowed">
              {started ? 'Event Started' : 'Sold Out'}
            </button>
          ) : !user ? (
            <p className="text-center text-gray-600 font-semibold">Sign in to reserve tickets.</p>
          ) : (
            <form onSubmit={handleBooking} className="space-y-4">
              <label className="flex items-center gap-4 text-sm font-bold text-gray-700">
                Tickets:
                <input
                  type="number"
                  min="1"
                  max={event.available_seats}
                  step="1"
                  required
                  value={quantity}
                  onChange={(e) => setQuantity(e.target.value)}
                  className="w-24 border border-gray-300 rounded-lg px-3 py-2"
                />
              </label>
              <button
                type="submit"
                disabled={submitting}
                className="w-full bg-indigo-600 hover:bg-indigo-700 text-white font-bold py-3.5 rounded-xl shadow-md"
              >
                {submitting
                  ? 'Processing...'
                  : `Confirm Booking ($${(price * quantity).toFixed(2)})`}
              </button>
            </form>
          )}
        </div>
      </div>
    </div>
  );
}