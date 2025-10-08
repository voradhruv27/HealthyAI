import axios from "axios";

// Create axios instance with default config
// const api = axios.create({
//   baseURL: process.env.NODE_ENV === 'production' ? '' : 'http://localhost:5000',
//   withCredentials: true, // Important for session cookies
//   headers: {
//     'Content-Type': 'application/json',
//   },
// });

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL; // Default fallback



const api = axios.create({
  baseURL: API_BASE_URL,
  withCredentials: true, // only if using cookies
  headers: {
    "Content-Type": "application/json",
  },
});

// ✅ Request interceptor – attaches token from localStorage
api.interceptors.request.use(
  (config) => {
    const user = JSON.parse(localStorage.getItem("user"));
    const token = user?.token;

    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }

    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// ✅ Response interceptor – handles 401 Unauthorized
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      // Remove user and redirect to login if unauthorized
      localStorage.removeItem("user");
      if (
        window.location.pathname !== "/login" &&
        window.location.pathname !== "/register"
      ) {
        window.location.href = "/login";
      }
    }
    return Promise.reject(error);
  }
);

export default api;
