/**
 * Home.jsx — Main feed page with offline-safe loading
 */

import { useState, useEffect, useRef, useCallback } from "react";
import { getNearbyListings, getAllListings, WS_URL } from "../services/api";
import ListingCard from "../components/ListingCard";
import { Link, useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";

const REFRESH_INTERVAL_MS = 60000;

export default function Home() {
  const [listings, setListings] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [location, setLocation] = useState(null);
  const [locError, setLocError] = useState(false);
  const [wsStatus, setWsStatus] = useState("connecting");
  const [newAlert, setNewAlert] = useState(null);
  const [filter, setFilter] = useState("all");
  const [radiusKm, setRadiusKm] = useState(10);
  const [backendDown, setBackendDown] = useState(false);

  const { auth, logout } = useAuth();
  const navigate = useNavigate();

  const wsRef = useRef(null);
  const timerRef = useRef(null);

  // ─── Fetch listings ──────────────────────────────────────────────────────

  const fetchListings = useCallback(async () => {
    setError(null);
    try {
      let data;
      if (location) {
        data = await getNearbyListings({
          latitude: location.lat,
          longitude: location.lon,
          radius_km: radiusKm,
          limit: 40,
        });
      } else {
        data = await getAllListings({ limit: 40 });
      }
      setBackendDown(false);
      // Normalize: backend may return an array or an object like { listings: [...] } / { items: [...] }
      const arr = Array.isArray(data)
        ? data
        : data?.listings ?? data?.items ?? data?.results ?? [];
      setListings(arr);
    } catch (e) {
      // Don't show error if it's just backend offline — show friendly message
      if (e.message?.includes("Network") || e.message?.includes("ECONNREFUSED") || e.message?.includes("Failed to fetch")) {
        setBackendDown(true);
      } else {
        setError(e.message);
      }
    } finally {
      setLoading(false);
    }
  }, [location, radiusKm]);

  // ─── Geolocation ─────────────────────────────────────────────────────────

  useEffect(() => {
    if (!navigator.geolocation) {
      setLocError(true);
      setLocation({ lat: 22.8046, lon: 86.2029 });
      return;
    }
    navigator.geolocation.getCurrentPosition(
      (pos) => setLocation({ lat: pos.coords.latitude, lon: pos.coords.longitude }),
      () => {
        setLocError(true);
        setLocation({ lat: 22.8046, lon: 86.2029 });
      },
      { timeout: 6000 }
    );
  }, []);

  useEffect(() => {
    fetchListings();
    timerRef.current = setInterval(fetchListings, REFRESH_INTERVAL_MS);
    return () => clearInterval(timerRef.current);
  }, [fetchListings]);

  // ─── WebSocket (non-blocking) ─────────────────────────────────────────────

  useEffect(() => {
    let retryTimeout;
    let mounted = true;

    const connect = () => {
      if (!mounted) return;
      try {
        const ws = new WebSocket(WS_URL);
        wsRef.current = ws;
        const timeout = setTimeout(() => {
          if (ws.readyState !== 1) {
            ws.close();
            setWsStatus("offline");
          }
        }, 5000);

        ws.onopen = () => {
          clearTimeout(timeout);
          if (mounted) setWsStatus("live");
        };

        ws.onmessage = (evt) => {
          try {
            const msg = JSON.parse(evt.data);
            if (msg.event === "new_listing") {
              setNewAlert(msg.data);
              fetchListings();
              setTimeout(() => setNewAlert(null), 5000);
            }
            if (msg.event === "listing_reserved") {
              setListings((prev) =>
                prev.map((l) =>
                  l.id === msg.data.listing_id ? { ...l, status: "reserved" } : l
                )
              );
            }
          } catch {}
        };

        ws.onclose = () => {
          clearTimeout(timeout);
          if (mounted) {
            setWsStatus("offline");
            retryTimeout = setTimeout(connect, 8000);
          }
        };

        ws.onerror = () => {
          clearTimeout(timeout);
          ws.close();
        };
      } catch {
        setWsStatus("offline");
      }
    };

    connect();
    return () => {
      mounted = false;
      clearTimeout(retryTimeout);
      wsRef.current?.close();
    };
  }, [fetchListings]);

  // Ping keepalive
  useEffect(() => {
    const ping = setInterval(() => {
      if (wsRef.current?.readyState === 1) wsRef.current.send("ping");
    }, 20000);
    return () => clearInterval(ping);
  }, []);

  const filtered = listings.filter((l) => {
    if (filter === "all") return true;
    if (filter === "critical") return l.priority === "critical" || l.priority === "high";
    return l.intent === filter;
  });

  const handleReserve = (id) => {
    setListings((prev) =>
      prev.map((l) => (l.id === id ? { ...l, status: "reserved" } : l))
    );
  };

  return (
    <div className="min-h-screen bg-zinc-950 text-white">
      {/* Header */}
      <header className="sticky top-0 z-40 bg-zinc-950/90 backdrop-blur border-b border-zinc-800 px-4 py-3">
        <div className="max-w-6xl mx-auto flex items-center justify-between gap-3 flex-wrap">
          <div className="flex items-center gap-2">
            <span className="text-2xl">🥗</span>
            <span className="font-bold text-emerald-400 text-lg">FoodShare</span>
          </div>
          <div className="flex items-center gap-2 flex-wrap">
            <span
              className={`flex items-center gap-1.5 text-xs px-2 py-1 rounded-full border font-medium
                ${wsStatus === "live"
                  ? "border-emerald-600 text-emerald-400 bg-emerald-950/40"
                  : wsStatus === "connecting"
                  ? "border-yellow-600 text-yellow-400 bg-yellow-950/40"
                  : "border-zinc-600 text-zinc-400 bg-zinc-900"
                }`}
            >
              <span className={`w-1.5 h-1.5 rounded-full ${wsStatus === "live" ? "bg-emerald-400 animate-pulse" : "bg-zinc-500"}`} />
              {wsStatus === "live" ? "Live" : wsStatus === "connecting" ? "Connecting…" : "Offline"}
            </span>
            <Link
              to="/create"
              className="bg-emerald-600 hover:bg-emerald-500 text-white font-semibold text-sm px-4 py-1.5 rounded-xl transition-all"
            >
              + Donate Food
            </Link>
            <Link
              to="/map"
              className="border border-zinc-700 hover:border-emerald-600 text-zinc-300 hover:text-white text-sm px-4 py-1.5 rounded-xl transition-all"
            >
              🗺️ Map
            </Link>
            {auth ? (
              <div className="flex items-center gap-2">
                <span className="text-xs text-zinc-400 hidden sm:block">
                  {auth.role === "ngo" ? "🏛️" : "🍽️"} {auth.name}
                </span>
                <button
                  onClick={() => { logout(); navigate("/login"); }}
                  className="border border-zinc-700 hover:border-red-600 text-zinc-400 hover:text-red-400 text-xs px-3 py-1.5 rounded-xl transition-all"
                >
                  Sign out
                </button>
              </div>
            ) : (
              <Link
                to="/login"
                className="border border-zinc-700 hover:border-emerald-600 text-zinc-300 hover:text-white text-xs px-3 py-1.5 rounded-xl transition-all"
              >
                Sign in
              </Link>
            )}
          </div>
        </div>
      </header>

      <main className="max-w-6xl mx-auto px-4 py-6">
        {/* Backend offline banner */}
        {backendDown && (
          <div className="mb-4 bg-yellow-950/80 border border-yellow-700 rounded-xl px-4 py-3 flex items-center gap-3">
            <span className="text-xl">⚠️</span>
            <div>
              <p className="text-yellow-300 text-sm font-semibold">Backend server is offline</p>
              <p className="text-yellow-500 text-xs">Start the backend: <code className="bg-zinc-900 px-1 rounded">python -m uvicorn app.main:app --reload --port 8000</code></p>
            </div>
            <button onClick={fetchListings} className="ml-auto text-xs bg-yellow-700 hover:bg-yellow-600 text-white px-3 py-1.5 rounded-lg">
              Retry
            </button>
          </div>
        )}

        {/* New listing alert */}
        {newAlert && (
          <div className="mb-4 bg-emerald-950/80 border border-emerald-500 rounded-xl px-4 py-3 flex items-center gap-3 animate-fade-in">
            <span className="text-xl">🆕</span>
            <p className="text-emerald-300 text-sm">
              <strong>New listing:</strong> {newAlert.food_type} — {newAlert.quantity} by{" "}
              {newAlert.donor_name || "Anonymous"} ({newAlert.priority} priority)
            </p>
            <button onClick={() => setNewAlert(null)} className="ml-auto text-zinc-500 hover:text-white text-lg">×</button>
          </div>
        )}

        {/* Controls */}
        <div className="flex flex-wrap items-center gap-3 mb-6">
          <div className="flex items-center gap-2 text-sm text-zinc-400">
            <span>📍</span>
            <span>
              {location
                ? locError ? "Using default location (Jamshedpur)" : `${location.lat.toFixed(3)}, ${location.lon.toFixed(3)}`
                : "Getting location…"}
            </span>
          </div>
          <div className="flex items-center gap-2 text-sm">
            <span className="text-zinc-400">Radius:</span>
            <input
              type="range" min="1" max="50" value={radiusKm}
              onChange={(e) => setRadiusKm(Number(e.target.value))}
              className="accent-emerald-500 w-24"
            />
            <span className="text-emerald-400 font-medium w-10">{radiusKm} km</span>
          </div>
          <div className="flex gap-1 bg-zinc-900 rounded-xl p-1 ml-auto">
            {[
              { key: "all", label: "All" },
              { key: "donation", label: "🎁 Free" },
              { key: "selling", label: "💰 Selling" },
              { key: "critical", label: "🔴 Urgent" },
            ].map(({ key, label }) => (
              <button
                key={key}
                onClick={() => setFilter(key)}
                className={`px-3 py-1 rounded-lg text-sm font-medium transition-all
                  ${filter === key ? "bg-emerald-600 text-white" : "text-zinc-400 hover:text-white"}`}
              >
                {label}
              </button>
            ))}
          </div>
        </div>

        {/* Content */}
        {loading ? (
          <div className="flex items-center justify-center h-64">
            <div className="flex flex-col items-center gap-3">
              <div className="w-10 h-10 border-2 border-emerald-500 border-t-transparent rounded-full animate-spin" />
              <p className="text-zinc-400 text-sm">Loading nearby food…</p>
            </div>
          </div>
        ) : error ? (
          <div className="text-center py-16">
            <p className="text-red-400 mb-4">⚠️ {error}</p>
            <button onClick={fetchListings} className="text-sm text-emerald-400 underline">Retry</button>
          </div>
        ) : filtered.length === 0 ? (
          <div className="text-center py-20">
            <p className="text-5xl mb-4">🍽️</p>
            <p className="text-zinc-400 text-lg">
              {backendDown ? "Connect the backend to see listings." : "No listings found nearby."}
            </p>
            <p className="text-zinc-600 text-sm mt-1">Try increasing the search radius or check back later.</p>
            <Link
              to="/create"
              className="inline-block mt-5 bg-emerald-600 hover:bg-emerald-500 text-white px-5 py-2 rounded-xl font-semibold transition-all"
            >
              Be the first to donate!
            </Link>
          </div>
        ) : (
          <>
            <p className="text-zinc-500 text-sm mb-4">
              Showing <span className="text-white font-medium">{filtered.length}</span>{" "}
              listing{filtered.length !== 1 ? "s" : ""}
            </p>
            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
              {filtered.map((listing) => (
                <ListingCard
                  key={listing.id}
                  listing={listing}
                  onReserve={handleReserve}
                  showDistance={!!location}
                />
              ))}
            </div>
          </>
        )}
      </main>
    </div>
  );
}
