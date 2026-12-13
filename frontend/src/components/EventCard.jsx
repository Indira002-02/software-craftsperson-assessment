import React from 'react';
import { Link } from 'react-router-dom';

const CATEGORY_FALLBACK_IMAGES = {
  music: 'https://images.unsplash.com/photo-1470225620780-dba8ba36b745?auto=format&fit=crop&w=800&q=80',
  conference: 'https://images.unsplash.com/photo-1505373877841-8d25f7d46678?auto=format&fit=crop&w=800&q=80',
  theater: 'https://images.unsplash.com/photo-1507676184212-d03ab07a01bf?auto=format&fit=crop&w=800&q=80',
  food: 'https://images.unsplash.com/photo-1555396273-367ea4eb4db5?auto=format&fit=crop&w=800&q=80',
  comedy: 'https://images.unsplash.com/photo-1585699324551-f6c309eedeca?auto=format&fit=crop&w=800&q=80',
  sports: 'https://images.unsplash.com/photo-1517649763962-0c623266ddc0?auto=format&fit=crop&w=800&q=80',
};

export default function EventCard({ event }) {
  const categoryKey = (event.category || '').toLowerCase();
  const fallbackUrl =
    CATEGORY_FALLBACK_IMAGES[categoryKey] ||
    'https://images.unsplash.com/photo-1492684223066-81342ee5ff30?auto=format&fit=crop&w=800&q=80';
  const displayImage = event.image_url || fallbackUrl;

  const handleImageError = (e) => {
    e.target.onerror = null;
    e.target.src = fallbackUrl;
  };

  return (
    <div className="bg-white rounded-xl shadow-md overflow-hidden hover:shadow-xl transition-all duration-300 border border-gray-100 flex flex-col h-full">
      <div className="relative h-48 w-full bg-gray-900 overflow-hidden">
        <img
          src={displayImage}
          alt={event.title}
          onError={handleImageError}
          className="w-full h-full object-cover transform hover:scale-105 transition-transform duration-500"
        />
        <span className="absolute top-3 right-3 bg-indigo-600 text-white text-xs font-bold px-3 py-1 rounded-full uppercase tracking-wider shadow">
          {event.category}
        </span>
      </div>

      <div className="p-5 flex flex-col flex-grow justify-between">
        <div>
          <h3 className="text-xl font-bold text-gray-900 mb-2 line-clamp-1">
            {event.title}
          </h3>
          <p className="text-gray-600 text-sm mb-4 line-clamp-2">
            {event.description}
          </p>
        </div>

        <div>
          <div className="flex items-center justify-between text-sm text-gray-500 mb-4">
            <span>📍 {event.venue}</span>
            <span className="font-bold text-indigo-600 text-base">
              ${event.ticket_price}
            </span>
          </div>

          <div className="flex items-center justify-between pt-3 border-t border-gray-100">
            <span className="text-xs font-semibold text-emerald-600">
              🎟️ {event.available_seats} seats left
            </span>
            <Link
              to={`/events/${event.id}`}
              className="bg-indigo-600 hover:bg-indigo-700 text-white text-sm font-semibold px-4 py-2 rounded-lg transition-colors shadow-sm"
            >
              Book Now
            </Link>
          </div>
        </div>
      </div>
    </div>
  );
}
