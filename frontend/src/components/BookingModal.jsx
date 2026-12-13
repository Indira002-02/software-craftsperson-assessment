import React, { useState } from 'react';
import API from '../services/api';
import { X, Calendar, MapPin, Tag, CheckCircle } from 'lucide-react';

export default function BookingModal({ event, isOpen, onClose, onBookingSuccess }) {
  const [tickets, setTickets] = useState(1);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [success, setSuccess] = useState(false);

  if (!isOpen || !event) return null;

  const handleBook = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError('');

    try {
      const res = await API.post(`/events/${event.id}/book`, { tickets });
      setSuccess(true);
      setTimeout(() => {
        onBookingSuccess(res.data);
        onClose();
        setSuccess(false);
      }, 1500);
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to book tickets');
    } finally {
      setLoading(false);
    }
  };

  const totalPrice = (event.ticket_price * tickets).toFixed(2);

  return (
    <div className="fixed inset-0 bg-black/60 backdrop-blur-sm z-50 flex items-center justify-center p-4">
      <div className="bg-white rounded-2xl shadow-2xl max-w-md w-full p-6 relative">
        <button
          onClick={onClose}
          className="absolute top-4 right-4 text-gray-400 hover:text-gray-600 p-1 rounded-full hover:bg-gray-100"
        >
          <X className="h-5 w-5" />
        </button>

        {success ? (
          <div className="py-8 text-center space-y-3">
            <CheckCircle className="h-16 w-16 text-emerald-500 mx-auto animate-bounce" />
            <h3 className="text-2xl font-bold text-gray-900">Booking Confirmed!</h3>
            <p className="text-gray-600 text-sm">
              You successfully reserved {tickets} ticket(s) for <span className="font-semibold">{event.title}</span>.
            </p>
          </div>
        ) : (
          <>
            <span className="inline-block px-3 py-1 bg-indigo-100 text-indigo-700 text-xs font-semibold rounded-full uppercase tracking-wider mb-2">
              {event.category}
            </span>
            <h2 className="text-2xl font-bold text-gray-900 mb-1">{event.title}</h2>
            
            <div className="space-y-2 my-4 text-sm text-gray-600 border-y py-3">
              <div className="flex items-center space-x-2">
                <MapPin className="h-4 w-4 text-indigo-500" />
                <span>{event.venue}</span>
              </div>
              <div className="flex items-center space-x-2">
                <Calendar className="h-4 w-4 text-indigo-500" />
                <span>{new Date(event.date_time).toLocaleString()}</span>
              </div>
              <div className="flex items-center space-x-2">
                <Tag className="h-4 w-4 text-indigo-500" />
                <span>${event.ticket_price.toFixed(2)} per ticket</span>
              </div>
            </div>

            {error && (
              <div className="bg-red-50 border-l-4 border-red-500 text-red-700 p-3 rounded text-sm mb-4">
                {error}
              </div>
            )}

            <form onSubmit={handleBook} className="space-y-4">
              <div>
                <label className="block text-xs font-semibold text-gray-700 uppercase mb-1">Number of Tickets</label>
                <div className="flex items-center space-x-3">
                  <input
                    type="number"
                    min="1"
                    max={event.available_seats}
                    value={tickets}
                    onChange={(e) => setTickets(Math.max(1, parseInt(e.target.value) || 1))}
                    className="w-24 px-3 py-2 border rounded-lg focus:ring-2 focus:ring-indigo-500 focus:outline-none text-center font-bold text-lg"
                  />
                  <span className="text-sm text-gray-500">
                    ({event.available_seats} available)
                  </span>
                </div>
              </div>

              <div className="bg-gray-50 p-4 rounded-xl flex items-center justify-between">
                <span className="font-medium text-gray-700">Total Price:</span>
                <span className="text-2xl font-extrabold text-indigo-600">${totalPrice}</span>
              </div>

              <button
                type="submit"
                disabled={loading || event.available_seats < 1}
                className="w-full bg-indigo-600 hover:bg-indigo-700 text-white font-semibold py-3 rounded-xl shadow-lg transition duration-200 disabled:opacity-50"
              >
                {loading ? 'Processing...' : 'Confirm & Reserve Tickets'}
              </button>
            </form>
          </>
        )}
      </div>
    </div>
  );
}
