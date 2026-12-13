import React, { useState, useEffect } from 'react';
import API from '../services/api';
import EventCard from './EventCard';

const CATEGORIES = [
  { id: 'all', label: 'All Events' },
  { id: 'concert', label: '🎵 Concert' },
  { id: 'conference', label: '💻 Conference' },
  { id: 'theatre', label: '🎭 Theatre' },
  { id: 'sports', label: '🥊 Sports' },
];

const FIELDS = [
  { name: 'q', label: 'Event name', type: 'text' },
  { name: 'venue', label: 'Venue', type: 'text' },
  { name: 'min_price', label: 'Min price', type: 'number' },
  { name: 'max_price', label: 'Max price', type: 'number' },
  { name: 'date_from', label: 'From date', type: 'date' },
  { name: 'date_to', label: 'To date', type: 'date' },
];

function getErrorText(err) {
  if (!err.response) {
    return 'Cannot connect to the server. Is Uvicorn running on port 8000?';
  }
  if (err.response.status === 401) {
    return 'Please sign in to view events.';
  }
  const detail = err.response.data?.detail;
  if (Array.isArray(detail)) {
    return detail.map((item) => item.msg).join(', ');
  }
  return detail || `Failed to load events (HTTP ${err.response.status}).`;
}

export default function HomePage() {
  const [filters, setFilters] = useState({ category: 'all' });
  const [events, setEvents] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  const setFilter = (name, value) => {
    setFilters((current) => ({ ...current, [name]: value }));
  };

  useEffect(() => {
    const controller = new AbortController();
    setLoading(true);

    // Short delay so the API isn't called on every keystroke
    const timer = setTimeout(async () => {
      const params = Object.fromEntries(
        Object.entries(filters).filter(([, value]) => value && value !== 'all')
      );
      const url = Object.keys(params).length ? '/events/search' : '/events';

      try {
        const res = await API.get(url, { params, signal: controller.signal });
        setEvents(Array.isArray(res.data) ? res.data : []);
        setError('');
      } catch (err) {
        if (!controller.signal.aborted) setError(getErrorText(err));
      } finally {
        if (!controller.signal.aborted) setLoading(false);
      }
    }, 300);

    return () => {
      clearTimeout(timer);
      controller.abort();
    };
  }, [filters]);

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
      <div className="text-center mb-10">
        <h1 className="text-4xl font-extrabold text-gray-900 tracking-tight sm:text-5xl mb-3">
          Discover & Book Upcoming Events
        </h1>
        <p className="text-lg text-gray-600 max-w-2xl mx-auto">
          Explore concerts, conferences, theatre and sports.
        </p>
      </div>

      <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-6 gap-3 mb-4">
        {FIELDS.map((field) => (
          <label key={field.name} className="text-xs font-semibold text-gray-600">
            {field.label}
            <input
              type={field.type}
              min={field.type === 'number' ? 0 : undefined}
              value={filters[field.name] || ''}
              onChange={(e) => setFilter(field.name, e.target.value)}
              className="mt-1 w-full border border-gray-300 rounded-xl px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500"
            />
          </label>
        ))}
      </div>

      <div className="flex flex-wrap items-center gap-2 mb-8">
        {CATEGORIES.map((cat) => (
          <button
            key={cat.id}
            onClick={() => setFilter('category', cat.id)}
            className={`px-4 py-2 rounded-xl text-xs font-bold shadow-sm ${
              filters.category === cat.id
                ? 'bg-indigo-600 text-white'
                : 'bg-white text-gray-700 hover:bg-gray-100 border border-gray-200'
            }`}
          >
            {cat.label}
          </button>
        ))}
        <button
          onClick={() => setFilters({ category: 'all' })}
          className="px-4 py-2 text-xs font-bold text-indigo-600 hover:underline"
        >
          Clear filters
        </button>
      </div>

      {loading ? (
        <div className="text-center py-16">
          <div className="inline-block animate-spin rounded-full h-10 w-10 border-4 border-indigo-600 border-t-transparent" />
          <p className="mt-3 text-gray-500 text-sm">Loading upcoming events...</p>
        </div>
      ) : error ? (
        <div role="alert" className="bg-red-50 border border-red-200 rounded-xl p-6 text-center text-red-600 text-sm font-semibold">
          {error}
        </div>
      ) : events.length === 0 ? (
        <div className="bg-white rounded-xl border border-gray-200 p-12 text-center shadow-sm">
          <h3 className="text-lg font-bold text-gray-800">No events found</h3>
          <p className="text-sm text-gray-500 mt-1">Try changing or clearing your filters.</p>
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {events.map((event) => (
            <EventCard key={event.id} event={event} />
          ))}
        </div>
      )}
    </div>
  );
}