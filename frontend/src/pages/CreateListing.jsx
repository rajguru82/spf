/**
 * CreateListing.jsx — Donor page to submit a surplus food listing
 * Supports: text input, voice input, GPS, and NLP result preview
 */

import { useState, useEffect } from "react";
import { useNavigate, Link } from "react-router-dom";
import { createListing } from "../services/api";
import VoiceInput from "../components/VoiceInput";

const EXAMPLE_PROMPTS = [
  "I have 10 kg of cooked rice and dal near Sakchi, Jamshedpur. Expires tonight.",
  "50 bread rolls available for free at MG Road Bangalore, best before 6pm today.",
  "Selling 5 kg fresh mangoes at half price near Sector 18 Noida, good for 2 days.",
  "Leftover biryani for 20 people available in Koramangala. Urgent - expires in 2 hours!",
  "Donated: 3 boxes of vegetables from my restaurant in Connaught Place, Delhi. Pickup today.",
];

const PRIORITY_COLORS = {
  critical: "text-red-400 bg-red-950/60 border-red-600",
  high:     "text-orange-400 bg-orange-950/60 border-orange-600",
  medium:   "text-yellow-400 bg-yellow-950/60 border-yellow-600",
  low:      "text-green-400 bg-green-950/60 border-green-600",
};

export default function CreateListing() {
  const navigate = useNavigate();

  const [rawText, setRawText] = useState("");
  const [donorName, setDonorName] = useState("");
  const [location, setLocation] = useState(null);
  const [locError, setLocError] = useState(false);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState(null);
  const [result, setResult] = useState(null); // NLP preview after submit
  const [charCount, setCharCount] = useState(0);

  // GPS
  useEffect(() => {
    if (!navigator.geolocation) {
      setLocError(true);
      return;
    }
    navigator.geolocation.getCurrentPosition(
      (pos) => setLocation({ lat: pos.coords.latitude, lon: pos.coords.longitude }),
      () => setLocError(true),
      { timeout: 6000 }
    );
  }, []);

  const handleTextChange = (val) => {
    setRawText(val);
    setCharCount(val.length);
    setResult(null);
    setError(null);
  };

  // Voice transcript → append to text area
  const handleTranscript = (text) => {
    setRawText((prev) => {
      const updated = prev ? `${prev} ${text}` : text;
      setCharCount(updated.length);
      return updated;
    });
  };

  const handleExampleClick = (prompt) => {
    handleTextChange(prompt);
  };

  const handleSubmit = async () => {
    if (!rawText.trim() || rawText.length < 5) {
      setError("Please describe the food you want to list (minimum 5 characters).");
      return;
    }
    setSubmitting(true);
    setError(null);

    try {
      const payload = {
        raw_text: rawText,
        donor_name: donorName || "Anonymous",
        latitude: location?.lat ?? null,
        longitude: location?.lon ?? null,
      };
      const listing = await createListing(payload);
      setResult(listing);
    } catch (e) {
      setError(e.message);
    } finally {
      setSubmitting(false);
    }
  };

  // After success, show result for 3s then redirect
  useEffect(() => {
    if (!result) return;
    const t = setTimeout(() => navigate("/"), 4000);
    return () => clearTimeout(t);
  }, [result, navigate]);

  return (
    <div className="min-h-screen bg-zinc-950 text-white">
      {/* Header */}
      <header className="sticky top-0 z-40 bg-zinc-950/90 backdrop-blur border-b border-zinc-800 px-4 py-3">
        <div className="max-w-3xl mx-auto flex items-center gap-3">
          <Link to="/" className="text-zinc-400 hover:text-white transition-colors text-sm">
            ← Back
          </Link>
          <span className="text-emerald-400 font-bold">Donate / List Food</span>
        </div>
      </header>

      <main className="max-w-3xl mx-auto px-4 py-8">
        {result ? (
          /* ── Success state ── */
          <SuccessView listing={result} />
        ) : (
          <div className="flex flex-col gap-6">
            <div>
              <h1 className="text-2xl font-bold text-white mb-1">
                List Surplus Food 🍱
              </h1>
              <p className="text-zinc-400 text-sm">
                Describe your food in plain English. Our AI will extract the details automatically.
              </p>
            </div>

            {/* GPS status */}
            <div
              className={`flex items-center gap-2 text-xs px-3 py-2 rounded-xl border
                ${location
                  ? "border-emerald-700 text-emerald-400 bg-emerald-950/30"
                  : "border-zinc-700 text-zinc-500 bg-zinc-900"
                }`}
            >
              {location ? (
                <>
                  <span>📍</span>
                  <span>
                    GPS captured: {location.lat.toFixed(4)}, {location.lon.toFixed(4)}
                  </span>
                </>
              ) : locError ? (
                <>
                  <span>⚠️</span>
                  <span>GPS unavailable — location will be extracted from text</span>
                </>
              ) : (
                <>
                  <span className="animate-spin">⏳</span>
                  <span>Getting your location…</span>
                </>
              )}
            </div>

            {/* Donor name */}
            <div>
              <label className="block text-sm text-zinc-400 mb-1.5">
                Your name (optional)
              </label>
              <input
                type="text"
                placeholder="e.g. Priya, Arjun's Restaurant, NGO Asha"
                value={donorName}
                onChange={(e) => setDonorName(e.target.value)}
                className="w-full bg-zinc-900 border border-zinc-700 focus:border-emerald-500 text-white rounded-xl px-4 py-2.5 text-sm outline-none transition-colors"
              />
            </div>

            {/* Text input */}
            <div>
              <label className="block text-sm text-zinc-400 mb-1.5">
                Describe your food <span className="text-red-400">*</span>
              </label>
              <textarea
                rows={5}
                value={rawText}
                onChange={(e) => handleTextChange(e.target.value)}
                placeholder="e.g. I have 5 kg of leftover dal and 3 kg rice near Bandra West, Mumbai. Expires in 3 hours. Free for anyone who can pick up."
                className="w-full bg-zinc-900 border border-zinc-700 focus:border-emerald-500 text-white rounded-xl px-4 py-3 text-sm outline-none resize-none transition-colors placeholder:text-zinc-600"
              />
              <div className="flex items-center justify-between mt-1">
                <VoiceInput onTranscript={handleTranscript} disabled={submitting} />
                <span className={`text-xs ${charCount > 10 ? "text-zinc-500" : "text-zinc-700"}`}>
                  {charCount} chars
                </span>
              </div>
            </div>

            {/* Example prompts */}
            <div>
              <p className="text-xs text-zinc-500 mb-2">💡 Try an example:</p>
              <div className="flex flex-wrap gap-2">
                {EXAMPLE_PROMPTS.map((ex, i) => (
                  <button
                    key={i}
                    onClick={() => handleExampleClick(ex)}
                    className="text-xs bg-zinc-800/80 hover:bg-zinc-700 text-zinc-300 px-3 py-1.5 rounded-lg border border-zinc-700 transition-all text-left"
                  >
                    {ex.slice(0, 50)}…
                  </button>
                ))}
              </div>
            </div>

            {/* What NLP will extract */}
            <div className="bg-zinc-900/60 border border-zinc-800 rounded-xl p-4">
              <p className="text-xs text-zinc-500 mb-2 font-semibold uppercase tracking-wide">
                🤖 AI will auto-extract
              </p>
              <div className="grid grid-cols-3 gap-2">
                {[
                  { icon: "🍛", label: "Food Type" },
                  { icon: "📦", label: "Quantity" },
                  { icon: "⏰", label: "Expiry" },
                  { icon: "📍", label: "Location" },
                  { icon: "🎁", label: "Intent" },
                  { icon: "🚨", label: "Priority" },
                ].map(({ icon, label }) => (
                  <div
                    key={label}
                    className="flex items-center gap-1.5 text-xs text-zinc-400"
                  >
                    <span>{icon}</span>
                    <span>{label}</span>
                  </div>
                ))}
              </div>
            </div>

            {/* Error */}
            {error && (
              <div className="bg-red-950/60 border border-red-700 text-red-300 rounded-xl px-4 py-3 text-sm">
                ⚠️ {error}
              </div>
            )}

            {/* Submit */}
            <button
              onClick={handleSubmit}
              disabled={submitting || rawText.trim().length < 5}
              className="w-full py-3 rounded-xl font-bold text-base bg-emerald-600 hover:bg-emerald-500
                disabled:opacity-40 disabled:cursor-not-allowed transition-all active:scale-95"
            >
              {submitting ? (
                <span className="flex items-center justify-center gap-2">
                  <span className="w-4 h-4 border-2 border-white border-t-transparent rounded-full animate-spin" />
                  Analyzing with AI…
                </span>
              ) : (
                "🚀 Submit Listing"
              )}
            </button>

            {submitting && (
              <p className="text-center text-xs text-zinc-500">
                Running NLP pipeline — extracting food type, quantity, expiry, location…
              </p>
            )}
          </div>
        )}
      </main>
    </div>
  );
}

function SuccessView({ listing }) {
  const cfg = {
    critical: "text-red-400",
    high:     "text-orange-400",
    medium:   "text-yellow-400",
    low:      "text-green-400",
  };

  return (
    <div className="flex flex-col items-center gap-6 text-center py-10">
      <div className="text-6xl animate-bounce">🎉</div>
      <h2 className="text-2xl font-bold text-white">Listing Created!</h2>
      <p className="text-zinc-400 text-sm">
        Your food has been listed. Redirecting to home in a moment…
      </p>

      {/* NLP extraction result card */}
      <div className="w-full bg-zinc-900 border border-zinc-700 rounded-2xl p-5 text-left">
        <p className="text-xs text-zinc-500 uppercase tracking-wide mb-3 font-semibold">
          🤖 AI Extracted
        </p>
        <div className="grid grid-cols-2 gap-3 text-sm">
          <Field label="Food Type" value={listing.food_type} />
          <Field label="Quantity" value={listing.quantity} />
          <Field label="Expiry" value={listing.expiry_time} />
          <Field label="Location" value={listing.location_text} />
          <Field label="Intent" value={listing.intent} />
          <div>
            <p className="text-zinc-500 text-xs mb-0.5">Priority</p>
            <p className={`font-bold capitalize ${cfg[listing.priority] || "text-white"}`}>
              {listing.priority}
            </p>
          </div>
        </div>
      </div>

      <Link
        to="/"
        className="bg-emerald-600 hover:bg-emerald-500 text-white font-semibold px-6 py-2.5 rounded-xl transition-all"
      >
        View All Listings →
      </Link>
    </div>
  );
}

function Field({ label, value }) {
  return (
    <div>
      <p className="text-zinc-500 text-xs mb-0.5">{label}</p>
      <p className="text-white font-medium capitalize">{value || "—"}</p>
    </div>
  );
}
