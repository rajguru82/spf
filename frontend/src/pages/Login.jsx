/**
 * Login.jsx — Login page for NGO and Restaurant users
 */

import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { loginUser } from "../services/api";
import { useAuth } from "../context/AuthContext";

export default function Login() {
  const { login } = useAuth();
  const navigate = useNavigate();

  const [form, setForm] = useState({ email: "", password: "" });
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const handleChange = (e) =>
    setForm((f) => ({ ...f, [e.target.name]: e.target.value }));

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError(null);
    setLoading(true);
    try {
      const data = await loginUser(form);
      login(data);
      navigate("/");
    } catch (err) {
      setError(err.message || "Login failed");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-zinc-950 flex items-center justify-center px-4">
      <div className="w-full max-w-md">
        {/* Logo */}
        <div className="text-center mb-8">
          <span className="text-4xl">🥗</span>
          <h1 className="text-2xl font-bold text-emerald-400 mt-2">FoodShare</h1>
          <p className="text-zinc-500 text-sm mt-1">Surplus Food Redistribution Platform</p>
        </div>

        <div className="bg-zinc-900 border border-zinc-800 rounded-2xl p-8">
          <h2 className="text-white text-xl font-bold mb-6">Sign In</h2>

          {error && (
            <div className="mb-4 bg-red-950/60 border border-red-700 rounded-xl px-4 py-3 text-red-400 text-sm">
              ⚠️ {error}
            </div>
          )}

          <form onSubmit={handleSubmit} className="space-y-4">
            <div>
              <label className="block text-zinc-400 text-sm mb-1.5">Email</label>
              <input
                type="email"
                name="email"
                required
                value={form.email}
                onChange={handleChange}
                placeholder="you@example.com"
                className="w-full bg-zinc-800 border border-zinc-700 focus:border-emerald-500 rounded-xl px-4 py-2.5 text-white text-sm outline-none transition-colors"
              />
            </div>

            <div>
              <label className="block text-zinc-400 text-sm mb-1.5">Password</label>
              <input
                type="password"
                name="password"
                required
                value={form.password}
                onChange={handleChange}
                placeholder="••••••••"
                className="w-full bg-zinc-800 border border-zinc-700 focus:border-emerald-500 rounded-xl px-4 py-2.5 text-white text-sm outline-none transition-colors"
              />
            </div>

            <button
              type="submit"
              disabled={loading}
              className="w-full bg-emerald-600 hover:bg-emerald-500 disabled:bg-zinc-700 disabled:text-zinc-500 text-white font-semibold py-2.5 rounded-xl transition-all mt-2"
            >
              {loading ? "Signing in…" : "Sign In"}
            </button>
          </form>

          <div className="mt-6 pt-6 border-t border-zinc-800 text-center">
            <p className="text-zinc-500 text-sm">Don't have an account?</p>
            <div className="flex gap-3 mt-3">
              <Link
                to="/register/ngo"
                className="flex-1 text-center py-2 border border-emerald-700 hover:border-emerald-500 text-emerald-400 hover:text-emerald-300 rounded-xl text-sm font-medium transition-all"
              >
                🏛️ NGO Register
              </Link>
              <Link
                to="/register/restaurant"
                className="flex-1 text-center py-2 border border-orange-700 hover:border-orange-500 text-orange-400 hover:text-orange-300 rounded-xl text-sm font-medium transition-all"
              >
                🍽️ Restaurant Register
              </Link>
            </div>
          </div>
        </div>

        <p className="text-center text-zinc-600 text-xs mt-6">
          Continue as guest? <Link to="/" className="text-zinc-400 underline">Browse listings</Link>
        </p>
      </div>
    </div>
  );
}
