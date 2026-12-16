// frontend/src/api.js

import axios from "axios";

const API_URL = import.meta.env.VITE_API_URL || "http://127.0.0.1:8000/api";

const api = axios.create({
  baseURL: API_URL,
});

// Attach the access token to every request, if we have one
api.interceptors.request.use((config) => {
  const token = localStorage.getItem("access_token");
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

// Turn a Django error response into one readable sentence
export function getErrorMessage(err, fallback = "Something went wrong.") {
  const data = err?.response?.data;
  if (!data) return fallback;

  // Errors like "Not found." or "Given token not valid"
  if (typeof data.detail === "string") return data.detail;

  // Field errors like { "password": ["This password is too short."] }
  for (const value of Object.values(data)) {
    if (Array.isArray(value) && value.length) return value[0];
    if (typeof value === "string") return value;
  }

  return fallback;
}

export default api;