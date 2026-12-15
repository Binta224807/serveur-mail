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

const fieldLabels: Record<string, string> = {
  password: "Mot de passe",
  new_password: "Nouveau mot de passe",
  current_password: "Mot de passe actuel",
  local_part: "Adresse (partie avant @)",
  domain: "Domaine",
  email: "E-mail",
  username: "Identifiant",
  address: "Adresse",
  mailbox: "Boîte",
  name: "Nom",
  quota_bytes: "Quota",
};

/** Extrait un message lisible depuis une erreur DRF/axios. */
export function apiError(e: unknown, fallback = "Une erreur est survenue."): string {
  if (!axios.isAxiosError(e)) return fallback;
  const data = e.response?.data;
  if (!data) return e.message === "Network Error" ? "Serveur injoignable." : fallback;
  if (typeof data === "string") return data;
  if (typeof data.detail === "string") return data.detail;
  // Erreurs de validation DRF : { champ: ["msg", ...] }
  const entries = Object.entries(data);
  if (!entries.length) return fallback;
  const [field, msgs] = entries[0];
  const msg = Array.isArray(msgs) ? String(msgs[0]) : String(msgs);
  const label = fieldLabels[field];
  if (field === "non_field_errors" || !label) return msg;
  return `${label} : ${msg}`;
}
