import React, { useState, useEffect } from 'react';

export default function AdminBookingsOverview() {
  const [allBookings, setAllBookings] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const token = localStorage.getItem('token');
    fetch('http://localhost:8000/api/admin/bookings', {
      headers: { Authorization: `Bearer ${token}` }
    })
      .then((res) => res.json())
      .then((data) => {
        setAllBookings(Array.isArray(data) ? data : []);
        setLoading(false);
      })
      .catch(() => setLoading(false));
  }, []);

  if (loading) return <p className="text-sm text-gray-500">Loading sales data...</p>;

  return (
    <div className="bg-white rounded-2xl shadow p-6 mt-6 border border-gray-100">
      <h2 className="text-xl font-bold text-gray-900 mb-4">📊 Customer Ticket Reservations</h2>
      <div className="overflow-x-auto">
        <table className="w-full text-left text-sm text-gray-600">
          <thead className="bg-gray-50 text-gray-700 uppercase text-xs">
            <tr>
              <th className="py-3 px-4">Booking ID</th>
              <th className="py-3 px-4">Customer Name</th>
              <th className="py-3 px-4">Email</th>
              <th className="py-3 px-4">Event</th>
              <th className="py-3 px-4">Tickets</th>
              <th className="py-3 px-4">Total Paid</th>
              <th className="py-3 px-4">Status</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-gray-100">
            {allBookings.map((b) => (
              <tr key={b.booking_id} className="hover:bg-gray-50">
                <td className="py-3 px-4 font-mono font-semibold text-indigo-600">#{b.booking_id}</td>
                <td className="py-3 px-4 font-bold text-gray-900">{b.user_name}</td>
                <td className="py-3 px-4">{b.user_email}</td>
                <td className="py-3 px-4 font-medium">{b.event_title}</td>
                <td className="py-3 px-4 font-bold">{b.tickets}</td>
                <td className="py-3 px-4 text-emerald-600 font-bold">${b.total_price}</td>
                <td className="py-3 px-4">
                  <span className={`px-2.5 py-1 text-xs font-bold rounded-full ${
                    b.status === 'cancelled' ? 'bg-red-100 text-red-700' : 'bg-emerald-100 text-emerald-800'
                  }`}>
                    {b.status}
                  </span>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
