/**
 * App.jsx — Root component with React Router v6 routes + Auth
 */

import { BrowserRouter, Routes, Route, Navigate } from "react-router-dom";
import { AuthProvider } from "./context/AuthContext";
import Home from "./pages/Home";
import CreateListing from "./pages/CreateListing";
import MapView from "./pages/MapView";
import Login from "./pages/Login";
import RegisterNGO from "./pages/RegisterNGO";
import RegisterRestaurant from "./pages/RegisterRestaurant";

export default function App() {
  return (
    <AuthProvider>
      <BrowserRouter>
        <Routes>
          <Route path="/"                     element={<Home />} />
          <Route path="/create"               element={<CreateListing />} />
          <Route path="/map"                  element={<MapView />} />
          <Route path="/login"                element={<Login />} />
          <Route path="/register/ngo"         element={<RegisterNGO />} />
          <Route path="/register/restaurant"  element={<RegisterRestaurant />} />
          <Route path="*"                     element={<Navigate to="/" replace />} />
        </Routes>
      </BrowserRouter>
    </AuthProvider>
  );
}
