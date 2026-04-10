/**
 * RegisterNGO.jsx — NGO registration with unique govt reg number
 */

import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { registerNGO } from "../services/api";
import { useAuth } from "../context/AuthContext";

export default function RegisterNGO() {
  const { login } = useAuth();
  const navigate = useNavigate();

  const [form, setForm] = useState({
    name: "", email: "", phone: "", password: "", confirm: "", ngo_reg_number: "",
  });
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const handleChange = (e) =>
    setForm((f) => ({ ...f, [e.target.name]: e.target.value }));

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError(null);

    if (form.password !== form.confirm) {
      setError("Passwords do not match");
      return;
    }
    if (form.ngo_reg_number.trim().length < 5) {
      setError("Please enter a valid NGO registration number");
      return;
    }

    setLoading(true);
    try {
      const data = await registerNGO({
        name: form.name,
        email: form.email,
        phone: form.phone,
        password: form.password,
        ngo_reg_number: form.ngo_reg_number.trim().toUpperCase(),
      });
      login(data);
      navigate("/");
    } catch (err) {
      setError(err.message || "Registration failed");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-zinc-950 flex items-center justify-center px-4 py-10">
      <div className="w-full max-w-md">
        <div className="text-center mb-8">
          <span className="text-4xl">🏛️</span>
          <h1 className="text-2xl font-bold text-emerald-400 mt-2">NGO Registration</h1>
          <p className="text-zinc-500 text-sm mt-1">Register your NGO to receive surplus food</p>
        </div>

        <div className="bg-zinc-900 border border-zinc-800 rounded-2xl p-8">
          {error && (
            <div className="mb-4 bg-red-950/60 border border-red-700 rounded-xl px-4 py-3 text-red-400 text-sm">
              ⚠️ {error}
            </div>
          )}

          <form onSubmit={handleSubmit} className="space-y-4">
            <Field label="NGO / Organisation Name" name="name" value={form.name} onChange={handleChange} placeholder="Helping Hands Foundation" required />
            <Field label="Email" name="email" type="email" value={form.email} onChange={handleChange} placeholder="ngo@example.com" required />
            <Field label="Phone" name="phone" type="tel" value={form.phone} onChange={handleChange} placeholder="+91 9876543210" />

            <div>
              <label className="block text-zinc-400 text-sm mb-1.5">
                NGO Registration Number
                <span className="ml-2 text-xs text-emerald-500 font-normal">(Unique govt-issued)</span>
              </label>
              <input
                name="ngo_reg_number"
                required
                value={form.ngo_reg_number}
                onChange={handleChange}
                placeholder="e.g. MH/2019/0012345"
                className="w-full bg-zinc-800 border border-zinc-700 focus:border-emerald-500 rounded-xl px-4 py-2.5 text-white text-sm outline-none transition-colors font-mono tracking-wide"
              />
              <p className="text-zinc-600 text-xs mt-1">
                As printed on your registration certificate from Ministry of Corporate Affairs / State Govt.
              </p>
            </div>

            <Field label="Password" name="password" type="password" value={form.password} onChange={handleChange} placeholder="Min 8 characters" required />
            <Field label="Confirm Password" name="confirm" type="password" value={form.confirm} onChange={handleChange} placeholder="Repeat password" required />

            <button
              type="submit"
              disabled={loading}
              className="w-full bg-emerald-600 hover:bg-emerald-500 disabled:bg-zinc-700 disabled:text-zinc-500 text-white font-semibold py-2.5 rounded-xl transition-all mt-2"
            >
              {loading ? "Creating account…" : "Register NGO"}
            </button>
          </form>

          <p className="text-center text-zinc-500 text-sm mt-5">
            Already have an account?{" "}
            <Link to="/login" className="text-emerald-400 hover:text-emerald-300 underline">Sign in</Link>
          </p>
        </div>
      </div>
    </div>
  );
}

function Field({ label, name, type = "text", value, onChange, placeholder, required }) {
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
        className="w-full bg-zinc-800 border border-zinc-700 focus:border-emerald-500 rounded-xl px-4 py-2.5 text-white text-sm outline-none transition-colors"
      />
    </div>
  );
}
