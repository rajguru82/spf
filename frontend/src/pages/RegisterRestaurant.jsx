/**
 * RegisterRestaurant.jsx — Restaurant registration with FSSAI licence number
 */

import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { registerRestaurant } from "../services/api";
import { useAuth } from "../context/AuthContext";

export default function RegisterRestaurant() {
  const { login } = useAuth();
  const navigate = useNavigate();

  const [form, setForm] = useState({
    name: "", email: "", phone: "", password: "", confirm: "", fssai_number: "",
  });
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const handleChange = (e) => {
    const { name, value } = e.target;
    // Allow only digits for FSSAI field, max 14
    if (name === "fssai_number") {
      if (/^\d{0,14}$/.test(value)) setForm((f) => ({ ...f, fssai_number: value }));
      return;
    }
    setForm((f) => ({ ...f, [name]: value }));
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError(null);

    if (form.password !== form.confirm) {
      setError("Passwords do not match");
      return;
    }
    if (form.fssai_number.length !== 14) {
      setError("FSSAI number must be exactly 14 digits");
      return;
    }

    setLoading(true);
    try {
      const data = await registerRestaurant({
        name: form.name,
        email: form.email,
        phone: form.phone,
        password: form.password,
        fssai_number: form.fssai_number,
      });
      login(data);
      navigate("/");
    } catch (err) {
      setError(err.message || "Registration failed");
    } finally {
      setLoading(false);
    }
  };

  const fssaiLen = form.fssai_number.length;
  const fssaiColor =
    fssaiLen === 0 ? "border-zinc-700"
    : fssaiLen === 14 ? "border-emerald-500"
    : "border-orange-500";

  return (
    <div className="min-h-screen bg-zinc-950 flex items-center justify-center px-4 py-10">
      <div className="w-full max-w-md">
        <div className="text-center mb-8">
          <span className="text-4xl">🍽️</span>
          <h1 className="text-2xl font-bold text-orange-400 mt-2">Restaurant Registration</h1>
          <p className="text-zinc-500 text-sm mt-1">List your surplus food and reduce waste</p>
        </div>

        <div className="bg-zinc-900 border border-zinc-800 rounded-2xl p-8">
          {error && (
            <div className="mb-4 bg-red-950/60 border border-red-700 rounded-xl px-4 py-3 text-red-400 text-sm">
              ⚠️ {error}
            </div>
          )}

          <form onSubmit={handleSubmit} className="space-y-4">
            <Field label="Restaurant Name" name="name" value={form.name} onChange={handleChange} placeholder="Tasty Bites Restaurant" required color="orange" />
            <Field label="Email" name="email" type="email" value={form.email} onChange={handleChange} placeholder="owner@restaurant.com" required color="orange" />
            <Field label="Phone" name="phone" type="tel" value={form.phone} onChange={handleChange} placeholder="+91 9876543210" color="orange" />

            <div>
              <label className="block text-zinc-400 text-sm mb-1.5">
                FSSAI Licence Number
                <span className="ml-2 text-xs text-orange-500 font-normal">(14 digits)</span>
              </label>
              <div className="relative">
                <input
                  name="fssai_number"
                  required
                  value={form.fssai_number}
                  onChange={handleChange}
                  placeholder="10012345678901"
                  maxLength={14}
                  className={`w-full bg-zinc-800 border ${fssaiColor} focus:border-orange-400 rounded-xl px-4 py-2.5 text-white text-sm outline-none transition-colors font-mono tracking-widest pr-16`}
                />
                <span className={`absolute right-3 top-1/2 -translate-y-1/2 text-xs font-mono ${fssaiLen === 14 ? "text-emerald-400" : "text-zinc-500"}`}>
                  {fssaiLen}/14
                </span>
              </div>
              <p className="text-zinc-600 text-xs mt-1">
                Found on your FSSAI licence certificate issued by Food Safety and Standards Authority of India.
              </p>
            </div>

            <Field label="Password" name="password" type="password" value={form.password} onChange={handleChange} placeholder="Min 8 characters" required color="orange" />
            <Field label="Confirm Password" name="confirm" type="password" value={form.confirm} onChange={handleChange} placeholder="Repeat password" required color="orange" />

            <button
              type="submit"
              disabled={loading}
              className="w-full bg-orange-600 hover:bg-orange-500 disabled:bg-zinc-700 disabled:text-zinc-500 text-white font-semibold py-2.5 rounded-xl transition-all mt-2"
            >
              {loading ? "Creating account…" : "Register Restaurant"}
            </button>
          </form>

          <p className="text-center text-zinc-500 text-sm mt-5">
            Already have an account?{" "}
            <Link to="/login" className="text-orange-400 hover:text-orange-300 underline">Sign in</Link>
          </p>
        </div>
      </div>
    </div>
  );
}

function Field({ label, name, type = "text", value, onChange, placeholder, required, color = "emerald" }) {
  const focusClass = color === "orange" ? "focus:border-orange-400" : "focus:border-emerald-500";
  return (
    <div>
      <label className="block text-zinc-400 text-sm mb-1.5">{label}</label>
      <input
        type={type}
        name={name}
        required={required}
        value={value}
        onChange={onChange}
        placeholder={placeholder}
        className={`w-full bg-zinc-800 border border-zinc-700 ${focusClass} rounded-xl px-4 py-2.5 text-white text-sm outline-none transition-colors`}
      />
    </div>
  );
}
