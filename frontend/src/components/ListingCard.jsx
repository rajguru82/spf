/**
 * ListingCard.jsx — Card component for displaying a food listing
 * Props: listing, onReserve, showDistance
 */

import { useState } from "react";
import { reserveListing } from "../services/api";

const PRIORITY_CONFIG = {
  critical: {
    bg: "bg-red-950/60",
    border: "border-red-500",
    badge: "bg-red-500 text-white",
    glow: "shadow-red-500/20",
    label: "🔴 CRITICAL",
  },
  high: {
    bg: "bg-orange-950/40",
    border: "border-orange-400",
    badge: "bg-orange-500 text-white",
    glow: "shadow-orange-500/20",
    label: "🟠 HIGH",
  },
  medium: {
    bg: "bg-zinc-900/80",
    border: "border-emerald-600/40",
    badge: "bg-yellow-500 text-black",
    glow: "shadow-zinc-700/20",
    label: "🟡 MEDIUM",
  },
  low: {
    bg: "bg-zinc-900/60",
    border: "border-zinc-700",
    badge: "bg-zinc-600 text-white",
    glow: "shadow-none",
    label: "🟢 LOW",
  },
};

const INTENT_ICON = {
  donation: "🎁",
  selling: "💰",
  exchange: "🔄",
};

export default function ListingCard({ listing, onReserve, showDistance = true }) {
  const [reserving, setReserving] = useState(false);
  const [reserved, setReserved] = useState(listing.status === "reserved");
  const [error, setError] = useState(null);
  const [showModal, setShowModal] = useState(false);
  const [form, setForm] = useState({ user_name: "", user_phone: "" });

  const cfg = PRIORITY_CONFIG[listing.priority] || PRIORITY_CONFIG.medium;

  const handleReserveClick = () => {
    if (reserved || reserving) return;
    setShowModal(true);
    setError(null);
  };

  const handleSubmitReserve = async () => {
    if (!form.user_name.trim()) {
      setError("Please enter your name.");
      return;
    }
    setReserving(true);
    setError(null);
    try {
      await reserveListing({
        listing_id: listing.id,
        user_name: form.user_name,
        user_phone: form.user_phone,
      });
      setReserved(true);
      setShowModal(false);
      if (onReserve) onReserve(listing.id);
    } catch (e) {
      setError(e.message);
    } finally {
      setReserving(false);
    }
  };

  const timeAgo = (dateStr) => {
    const diff = (Date.now() - new Date(dateStr)) / 1000;
    if (diff < 60) return "just now";
    if (diff < 3600) return `${Math.floor(diff / 60)}m ago`;
    if (diff < 86400) return `${Math.floor(diff / 3600)}h ago`;
    return `${Math.floor(diff / 86400)}d ago`;
  };

  return (
    <>
      <div
        className={`relative rounded-2xl border ${cfg.border} ${cfg.bg} shadow-lg ${cfg.glow}
          p-5 flex flex-col gap-3 transition-all hover:scale-[1.01] hover:shadow-xl`}
      >
        {/* Priority badge */}
        <div className="flex items-center justify-between">
          <span className={`text-xs font-bold px-2 py-0.5 rounded-full ${cfg.badge}`}>
            {cfg.label}
          </span>
          <span className="text-xs text-zinc-500">
            {timeAgo(listing.created_at)}
          </span>
        </div>

        {/* Food type + intent */}
        <div className="flex items-start gap-2">
          <span className="text-2xl">
            {INTENT_ICON[listing.intent] || "🍱"}
          </span>
          <div>
            <h3 className="text-white font-bold text-lg leading-tight capitalize">
              {listing.food_type || "Food Items"}
            </h3>
            <p className="text-zinc-400 text-sm capitalize">
              {listing.intent || "donation"}
            </p>
          </div>
        </div>

        {/* Details grid */}
        <div className="grid grid-cols-2 gap-2 text-sm">
          <DetailPill icon="📦" label="Qty" value={listing.quantity || "—"} />
          <DetailPill icon="⏰" label="Expiry" value={listing.expiry_time || "—"} />
          <DetailPill icon="📍" label="Location" value={listing.location_text || "—"} />
          {showDistance && listing.distance_km != null && (
            <DetailPill
              icon="🗺️"
              label="Distance"
              value={`${listing.distance_km.toFixed(1)} km`}
            />
          )}
        </div>

        {/* Donor */}
        {listing.donor_name && (
          <p className="text-xs text-zinc-500">
            Donor: <span className="text-zinc-300">{listing.donor_name}</span>
          </p>
        )}

        {/* Image */}
        {listing.image_url && (
          <img
            src={listing.image_url}
            alt={listing.food_type}
            className="w-full h-32 object-cover rounded-xl"
            onError={(e) => (e.target.style.display = "none")}
          />
        )}

        {/* Reserve button */}
        <button
          onClick={handleReserveClick}
          disabled={reserved || reserving}
          className={`w-full py-2 rounded-xl font-semibold text-sm transition-all
            ${reserved
              ? "bg-zinc-700 text-zinc-400 cursor-not-allowed"
              : "bg-emerald-600 hover:bg-emerald-500 text-white active:scale-95 cursor-pointer"
            }`}
        >
          {reserved ? "✓ Reserved" : reserving ? "Reserving…" : "Reserve Now"}
        </button>

        {error && <p className="text-red-400 text-xs">{error}</p>}
      </div>

      {/* Reserve modal */}
      {showModal && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/70 backdrop-blur-sm p-4">
          <div className="bg-zinc-900 border border-zinc-700 rounded-2xl p-6 w-full max-w-sm shadow-2xl">
            <h2 className="text-white font-bold text-lg mb-4">
              Reserve: {listing.food_type || "Food Item"}
            </h2>
            <div className="flex flex-col gap-3">
              <input
                className="bg-zinc-800 text-white rounded-xl px-4 py-2 text-sm border border-zinc-600 focus:outline-none focus:border-emerald-500"
                placeholder="Your name *"
                value={form.user_name}
                onChange={(e) => setForm({ ...form, user_name: e.target.value })}
              />
              <input
                className="bg-zinc-800 text-white rounded-xl px-4 py-2 text-sm border border-zinc-600 focus:outline-none focus:border-emerald-500"
                placeholder="Phone (optional)"
                value={form.user_phone}
                onChange={(e) => setForm({ ...form, user_phone: e.target.value })}
              />
              {error && <p className="text-red-400 text-xs">{error}</p>}
              <div className="flex gap-2 mt-1">
                <button
                  onClick={() => setShowModal(false)}
                  className="flex-1 py-2 rounded-xl bg-zinc-700 text-zinc-300 hover:bg-zinc-600 text-sm"
                >
                  Cancel
                </button>
                <button
                  onClick={handleSubmitReserve}
                  disabled={reserving}
                  className="flex-1 py-2 rounded-xl bg-emerald-600 hover:bg-emerald-500 text-white font-semibold text-sm disabled:opacity-50"
                >
                  {reserving ? "Confirming…" : "Confirm"}
                </button>
              </div>
            </div>
          </div>
        </div>
      )}
    </>
  );
}

function DetailPill({ icon, label, value }) {
  return (
    <div className="flex items-center gap-1.5 bg-zinc-800/60 rounded-lg px-2 py-1.5">
      <span className="text-base">{icon}</span>
      <div className="min-w-0">
        <p className="text-zinc-500 text-xs leading-none">{label}</p>
        <p className="text-zinc-200 text-xs font-medium truncate">{value}</p>
      </div>
    </div>
  );
}
