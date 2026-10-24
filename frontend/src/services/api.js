import axios from "axios";

const configuredBaseUrl = (
  import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8000"
).replace(/\/+$/, "");
const apiBaseUrl = configuredBaseUrl.endsWith("/api")
  ? configuredBaseUrl
  : `${configuredBaseUrl}/api`;

export const api = axios.create({ baseURL: apiBaseUrl });

api.interceptors.request.use((config) => {
  const token = localStorage.getItem("access_token");

  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }

  return config;
});

export async function checkBackend() {
  const { data } = await api.get("/health");
  return data;
}

export async function checkDatabase() {
  const { data } = await api.get("/database-test");
  return data;
}

export async function getCurrentUser() {
  const { data } = await api.get("/me");
  return data.user;
}

export async function getAdminDashboard() {
  const { data } = await api.get("/admin/dashboard");
  return data;
}

export async function getTournaments() {
  const { data } = await api.get("/tournaments");
  return data;
}

export async function getMatches() {
  const { data } = await api.get("/matches");
  return data;
}

export async function createMatch(matchData) {
  const { data } = await api.post("/matches", matchData);
  return data;
}

export async function updateMatch(matchId, matchData) {
  const { data } = await api.put(`/matches/${matchId}`, matchData);
  return data;
}

export async function deleteMatch(matchId) {
  const { data } = await api.delete(`/matches/${matchId}`);
  return data;
}

export function clearAuth() {
  localStorage.removeItem("access_token");
  localStorage.removeItem("role");
  localStorage.removeItem("user");
}

export async function loginUser(email, password) {
  try {
    const { data } = await api.post("/auth/login", { email, password });
    return data;
  } catch (error) {
    const message = error.response?.data?.detail;
    throw new Error(message || "Login failed", { cause: error });
  }
}


export async function registerPlayer(name, email, password) {
  try {
    const { data } = await api.post("/auth/register", {
      name,
      email,
      password,
    });

    return data;
  } catch (error) {
    const message = error.response?.data?.detail;
    throw new Error(message || "Registration failed", {
      cause: error,
    });
  }
}

export async function getPlayers() {
  const { data } = await api.get("/players");
  return data;
}

