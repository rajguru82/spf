/**
 * api.js — Axios service layer with JWT auth header auto-injected
 */

import axios from "axios";

const BASE_URL = import.meta.env.VITE_API_URL || "http://localhost:8000";

const api = axios.create({
  baseURL: BASE_URL,
  timeout: 30000,
  headers: { "Content-Type": "application/json" },
});

// Attach JWT token from localStorage on every request
api.interceptors.request.use((config) => {
  try {
    const saved = localStorage.getItem("sfp_auth");
    if (saved) {
      const auth = JSON.parse(saved);
      if (auth?.access_token)
        config.headers.Authorization = `Bearer ${auth.access_token}`;
    }
  } catch {}
  return config;
});

api.interceptors.response.use(
  (res) => res,
  (err) => {
    const detail =
      err.response?.data?.detail ||
      err.response?.data?.error ||
      err.message ||
      "Unknown error";
    return Promise.reject(new Error(detail));
  }
);

// ─── Auth ─────────────────────────────────────────────────────────────────────

export const registerNGO = (data) =>
  api.post("/auth/register/ngo", data).then((r) => r.data);

export const registerRestaurant = (data) =>
  api.post("/auth/register/restaurant", data).then((r) => r.data);

export const loginUser = (data) =>
  api.post("/auth/login", data).then((r) => r.data);

export const getMe = () =>
  api.get("/auth/me").then((r) => r.data);

// ─── Listings ─────────────────────────────────────────────────────────────────

export const createListing = (data) =>
  api.post("/listings/create", data).then((r) => r.data);

export const getNearbyListings = ({ latitude, longitude, radius_km = 10, limit = 20 }) =>
  api.get("/listings/nearby", { params: { latitude, longitude, radius_km, limit } }).then((r) => r.data);

export const getAllListings = ({ status, limit = 50 } = {}) =>
  api.get("/listings/all", { params: { status, limit } }).then((r) => r.data);

export const getListing = (id) =>
  api.get(`/listings/${id}`).then((r) => r.data);

export const reserveListing = (data) =>
  api.post("/listings/reserve", data).then((r) => r.data);

export const updateListingStatus = (id, status) =>
  api.patch(`/listings/${id}/status`, null, { params: { status } }).then((r) => r.data);

// ─── Users ────────────────────────────────────────────────────────────────────

export const registerUser = (data) =>
  api.post("/users/register", data).then((r) => r.data);

export const getUser = (id) =>
  api.get(`/users/${id}`).then((r) => r.data);

export const listUsers = ({ role, limit = 50 } = {}) =>
  api.get("/users/", { params: { role, limit } }).then((r) => r.data);

export const WS_URL = BASE_URL.replace(/^http/, "ws") + "/ws";

export default api;
