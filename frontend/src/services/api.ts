import axios from "axios";

import { useAuthStore } from "@/stores/auth";

const api = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL ?? "/api",
  timeout: 15_000,
});

api.interceptors.request.use((config) => {
  const auth = useAuthStore();
  if (auth.accessToken) {
    config.headers.Authorization = `Bearer ${auth.accessToken}`;
  }
  return config;
});

api.interceptors.response.use(
  (response) => response,
  async (error) => {
    const auth = useAuthStore();
    const original = error.config;
    if (error.response?.status === 401 && auth.refreshToken && !original._retry) {
      original._retry = true;
      try {
        await auth.refresh();
        return api(original);
      } catch {
        auth.logout();
      }
    }
    return Promise.reject(error);
  },
);

export default api;

/** Extrait un message lisible depuis une erreur DRF/axios. */
export function apiError(e: unknown, fallback = "Une erreur est survenue."): string {
  if (!axios.isAxiosError(e)) return fallback;
  const data = e.response?.data;
  if (!data) return e.message === "Network Error" ? "Serveur injoignable." : fallback;
  if (typeof data === "string") return data;
  if (typeof data.detail === "string") return data.detail;
  // Erreurs de validation DRF : { champ: ["msg", ...] }
  const first = Object.values(data)[0];
  if (Array.isArray(first) && typeof first[0] === "string") return first[0];
  if (typeof first === "string") return first;
  return fallback;
}
