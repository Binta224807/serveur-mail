import axios from "axios";
import { defineStore } from "pinia";

interface AuthUser {
  id: number;
  email: string;
  username: string;
  role: "super_admin" | "admin" | "domain_manager" | "user";
}

const base = import.meta.env.VITE_API_BASE_URL ?? "/api";

export const useAuthStore = defineStore("auth", {
  state: () => ({
    accessToken: localStorage.getItem("access") ?? "",
    refreshToken: localStorage.getItem("refresh") ?? "",
    user: JSON.parse(localStorage.getItem("user") ?? "null") as AuthUser | null,
  }),
  getters: {
    isAuthenticated: (s) => Boolean(s.accessToken),
    isAdmin: (s) => s.user?.role === "super_admin" || s.user?.role === "admin",
    /** Tout rôle d'administration, y compris gestionnaire de domaine. */
    isStaff: (s) =>
      s.user?.role === "super_admin" ||
      s.user?.role === "admin" ||
      s.user?.role === "domain_manager",
  },
  actions: {
    async login(email: string, password: string) {
      const { data } = await axios.post(`${base}/auth/login/`, { email, password });
      this.accessToken = data.access;
      this.refreshToken = data.refresh;
      this.user = data.user;
      localStorage.setItem("access", data.access);
      localStorage.setItem("refresh", data.refresh);
      localStorage.setItem("user", JSON.stringify(data.user));
    },
    async refresh() {
      const { data } = await axios.post(`${base}/auth/refresh/`, {
        refresh: this.refreshToken,
      });
      this.accessToken = data.access;
      localStorage.setItem("access", data.access);
    },
    logout() {
      this.accessToken = "";
      this.refreshToken = "";
      this.user = null;
      localStorage.removeItem("access");
      localStorage.removeItem("refresh");
      localStorage.removeItem("user");
    },
  },
});
