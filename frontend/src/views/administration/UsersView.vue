<script setup lang="ts">
import { useMutation, useQuery, useQueryClient } from "@tanstack/vue-query";
import { ref } from "vue";

import api from "@/services/api";

const email = ref("");
const username = ref("");
const password = ref("");
const role = ref("user");
const queryClient = useQueryClient();

const { data: users, isLoading } = useQuery({
  queryKey: ["users"],
  queryFn: async () => (await api.get("/users/")).data.results,
});

const addUser = useMutation({
  mutationFn: () =>
    api.post("/users/", {
      email: email.value,
      username: username.value,
      password: password.value,
      role: role.value,
    }),
  onSuccess: () => {
    email.value = "";
    username.value = "";
    password.value = "";
    queryClient.invalidateQueries({ queryKey: ["users"] });
  },
});

const roles = [
  { value: "super_admin", label: "Super admin" },
  { value: "admin", label: "Admin" },
  { value: "domain_manager", label: "Gestionnaire de domaine" },
  { value: "user", label: "Utilisateur" },
];

const roleLabels: Record<string, string> = {
  super_admin: "Super admin",
  admin: "Admin",
  domain_manager: "Gestionnaire",
  user: "Utilisateur",
};
</script>

<template>
  <div class="space-y-6">
    <div class="flex flex-wrap items-center justify-between gap-4">
      <div>
        <h1 class="text-2xl font-semibold tracking-tight">Utilisateurs</h1>
        <p class="mt-1 text-sm text-gray-500">Comptes de la plateforme et leurs rôles</p>
      </div>
      <form class="flex gap-2" @submit.prevent="addUser.mutate()">
        <input v-model="username" required placeholder="Identifiant" class="input w-32" />
        <input v-model="email" required type="email" placeholder="email@…" class="input w-44" />
        <input v-model="password" required type="password" placeholder="Mot de passe" class="input w-36" />
        <select v-model="role" class="input">
          <option v-for="r in roles" :key="r.value" :value="r.value">{{ r.label }}</option>
        </select>
        <button class="btn-primary" type="submit">Créer</button>
      </form>
    </div>

    <p v-if="isLoading" class="text-sm text-gray-500">Chargement…</p>
    <div v-else class="card overflow-hidden">
      <table class="w-full text-left text-sm">
        <thead class="border-b border-gray-200 bg-gray-50/60 text-xs font-medium uppercase tracking-wide text-gray-500 dark:border-gray-800 dark:bg-gray-800/40 dark:text-gray-400">
          <tr>
            <th class="px-5 py-3">E-mail</th>
            <th class="px-5 py-3">Identifiant</th>
            <th class="px-5 py-3">Rôle</th>
            <th class="px-5 py-3">Statut</th>
          </tr>
        </thead>
        <tbody class="stagger">
          <tr v-for="u in users ?? []" :key="u.id" class="border-b border-gray-100 transition hover:bg-gray-50/60 dark:border-gray-800 dark:hover:bg-gray-800/40">
            <td class="px-5 py-3.5 font-medium">{{ u.email }}</td>
            <td class="px-5 py-3.5 text-gray-600 dark:text-gray-300">{{ u.username }}</td>
            <td class="px-5 py-3.5">
              <span
                class="badge"
                :class="u.role === 'super_admin' || u.role === 'admin'
                  ? 'bg-violet-50 text-violet-700 dark:bg-violet-600/10 dark:text-violet-400'
                  : u.role === 'domain_manager'
                    ? 'bg-brand-50 text-brand-700 dark:bg-brand-600/10 dark:text-brand-400'
                    : 'bg-gray-100 text-gray-600 dark:bg-gray-800 dark:text-gray-400'"
              >
                {{ roleLabels[u.role] ?? u.role }}
              </span>
            </td>
            <td class="px-5 py-3.5">
              <span
                class="badge"
                :class="u.is_suspended
                  ? 'bg-red-50 text-red-700 dark:bg-red-600/10 dark:text-red-400'
                  : u.is_active
                    ? 'bg-green-50 text-green-700 dark:bg-green-600/10 dark:text-green-400'
                    : 'bg-gray-100 text-gray-500 dark:bg-gray-800 dark:text-gray-400'"
              >
                {{ u.is_suspended ? "Suspendu" : u.is_active ? "Actif" : "Inactif" }}
              </span>
            </td>
          </tr>
        </tbody>
      </table>
    </div>
  </div>
</template>
