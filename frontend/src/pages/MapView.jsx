/**
 * MapView.jsx — Interactive map using Leaflet + OpenStreetMap (no API key needed)
 */

import { useState, useEffect } from "react";
import { MapContainer, TileLayer, Marker, Popup, useMap } from "react-leaflet";
import L from "leaflet";
import "leaflet/dist/leaflet.css";
import { getAllListings } from "../services/api";
import { Link } from "react-router-dom";

// Fix default marker icons broken by Vite bundling
delete L.Icon.Default.prototype._getIconUrl;
L.Icon.Default.mergeOptions({
  iconRetinaUrl: "https://unpkg.com/leaflet@1.9.4/dist/images/marker-icon-2x.png",
  iconUrl: "https://unpkg.com/leaflet@1.9.4/dist/images/marker-icon.png",
  shadowUrl: "https://unpkg.com/leaflet@1.9.4/dist/images/marker-shadow.png",
});

const PRIORITY_COLORS = {
  critical: "#ef4444",
  high:     "#f97316",
  medium:   "#eab308",
  low:      "#22c55e",
};

function makeIcon(color) {
  return L.divIcon({
    className: "",
    html: `<div style="
      width:22px;height:22px;border-radius:50%;
      background:${color};border:2.5px solid #fff;
      box-shadow:0 2px 6px rgba(0,0,0,0.5);
    "></div>`,
    iconSize: [22, 22],
    iconAnchor: [11, 11],
  });
}

const userIcon = L.divIcon({
  className: "",
  html: `<div style="
    width:18px;height:18px;border-radius:50%;
    background:#3b82f6;border:3px solid #fff;
    box-shadow:0 0 0 4px rgba(59,130,246,0.3);
  "></div>`,
  iconSize: [18, 18],
  iconAnchor: [9, 9],
});

function FlyToUser({ pos }) {
  const map = useMap();
  useEffect(() => {
    if (pos) map.flyTo([pos.lat, pos.lng], 13, { duration: 1.2 });
  }, [pos, map]);
  return null;
}

export default function MapView() {
  const [listings, setListings] = useState([]);
  const [loading, setLoading] = useState(true);
  const [selected, setSelected] = useState(null);
  const [userPos, setUserPos] = useState(null);
  const [mapRef, setMapRef] = useState(null);

  useEffect(() => {
    getAllListings({ limit: 100 })
      .then((data) => {
        const arr = Array.isArray(data)
          ? data
          : data?.listings ?? data?.items ?? data?.results ?? [];
        setListings(arr);
      })
      .catch(console.error)
      .finally(() => setLoading(false));
  }, []);

  useEffect(() => {
    navigator.geolocation?.getCurrentPosition(
      (pos) => setUserPos({ lat: pos.coords.latitude, lng: pos.coords.longitude }),
      () => setUserPos({ lat: 22.8046, lng: 86.2029 })
    );
  }, []);

  const withCoords = listings.filter((l) => l.latitude && l.longitude);
  const center = userPos ? [userPos.lat, userPos.lng] : [22.8046, 86.2029];

  const panTo = (l) => {
    setSelected(l);
    if (mapRef && l.latitude) {
      mapRef.flyTo([l.latitude, l.longitude], 15, { duration: 1 });
    }
  };

  return (
    <div className="min-h-screen bg-zinc-950 text-white flex flex-col">
      <header className="sticky top-0 z-[1000] bg-zinc-950/90 backdrop-blur border-b border-zinc-800 px-4 py-3">
        <div className="max-w-6xl mx-auto flex items-center gap-3 justify-between">
          <div className="flex items-center gap-3">
            <Link to="/" className="text-zinc-400 hover:text-white text-sm">← Back</Link>
            <span className="text-emerald-400 font-bold">🗺️ Map View</span>
          </div>
          <span className="text-xs text-zinc-500">{withCoords.length} listings on map</span>
        </div>
      </header>

      <div className="flex flex-1 overflow-hidden">
        <aside className="w-72 bg-zinc-900 border-r border-zinc-800 overflow-y-auto flex-shrink-0 hidden md:block">
          <div className="p-3">
            <p className="text-xs text-zinc-500 uppercase tracking-wide font-semibold mb-3">Nearby Food</p>
            {loading ? (
              <p className="text-zinc-600 text-sm">Loading…</p>
            ) : listings.length === 0 ? (
              <p className="text-zinc-600 text-sm">No listings found.</p>
            ) : (
              listings.map((l) => (
                <button
                  key={l.id}
                  onClick={() => panTo(l)}
                  className={`w-full text-left p-2.5 rounded-xl mb-1.5 border transition-all text-sm
                    ${selected?.id === l.id
                      ? "border-emerald-500 bg-emerald-950/50"
                      : "border-zinc-800 hover:border-zinc-600 bg-zinc-800/40"
                    }`}
                >
                  <div className="flex items-center justify-between mb-1">
                    <span className="font-semibold text-white capitalize truncate">{l.food_type || "Food"}</span>
                    <PriorityDot priority={l.priority} />
                  </div>
                  <p className="text-zinc-500 text-xs truncate">{l.location_text || "—"}</p>
                  <p className="text-zinc-600 text-xs">{l.expiry_time || "—"}</p>
                </button>
              ))
            )}
          </div>
        </aside>

        <div className="flex-1 relative">
          <MapContainer
            center={center}
            zoom={13}
            style={{ height: "100%", width: "100%", minHeight: "500px" }}
            ref={setMapRef}
          >
            <TileLayer
              attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
              url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
            />
            {userPos && <FlyToUser pos={userPos} />}
            {userPos && (
              <Marker position={[userPos.lat, userPos.lng]} icon={userIcon}>
                <Popup>📍 You are here</Popup>
              </Marker>
            )}
            {withCoords.map((l) => (
              <Marker
                key={l.id}
                position={[l.latitude, l.longitude]}
                icon={makeIcon(PRIORITY_COLORS[l.priority] || "#22c55e")}
                eventHandlers={{ click: () => setSelected(l) }}
              >
                <Popup>
                  <div style={{ minWidth: 160 }}>
                    <p style={{ fontWeight: "bold", marginBottom: 4 }}>🍱 {l.food_type || "Food"}</p>
                    <p style={{ fontSize: 12, color: "#666" }}>Qty: {l.quantity || "—"}</p>
                    <p style={{ fontSize: 12, color: "#666" }}>Donor: {l.donor_name || "—"}</p>
                    <p style={{ fontSize: 12, color: "#666" }}>Expiry: {l.expiry_time || "—"}</p>
                    {l.latitude && l.longitude && (
                      <a
                        href={`https://www.google.com/maps/dir/?api=1&destination=${l.latitude},${l.longitude}`}
                        target="_blank"
                        rel="noreferrer"
                        style={{ display:"inline-block", marginTop:8, padding:"4px 10px", background:"#16a34a", color:"#fff", borderRadius:6, fontSize:12, textDecoration:"none" }}
                      >
                        Navigate →
                      </a>
                    )}
                  </div>
                </Popup>
              </Marker>
            ))}
          </MapContainer>

          <div className="absolute bottom-4 right-4 z-[999] bg-zinc-900/90 backdrop-blur border border-zinc-700 rounded-xl px-3 py-2 flex flex-col gap-1.5">
            {Object.entries(PRIORITY_COLORS).map(([p, c]) => (
              <span key={p} className="flex items-center gap-2 text-xs text-zinc-300 capitalize">
                <span className="w-3 h-3 rounded-full flex-shrink-0" style={{ background: c }} />
                {p}
              </span>
            ))}
            <span className="flex items-center gap-2 text-xs text-zinc-300">
              <span className="w-3 h-3 rounded-full flex-shrink-0 bg-blue-500" />You
            </span>
          </div>
        </div>
      </div>
    </div>
  );
}

function PriorityDot({ priority }) {
  const colors = { critical:"bg-red-500", high:"bg-orange-500", medium:"bg-yellow-500", low:"bg-green-500" };
  return <span className={`w-2.5 h-2.5 rounded-full flex-shrink-0 ${colors[priority] || "bg-zinc-500"}`} />;
}
