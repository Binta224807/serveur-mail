<script setup lang="ts">
import { useMutation, useQuery, useQueryClient } from "@tanstack/vue-query";
import { Pause, Play, Trash2 } from "@lucide/vue";
import { ref } from "vue";

import api, { apiError } from "@/services/api";
import PasswordInput from "@/components/PasswordInput.vue";
import { roleLabel } from "@/utils/labels";
import { generatePassword } from "@/utils/password";

const email = ref("");
const username = ref("");
const password = ref("");
const role = ref("user");
const error = ref("");
const queryClient = useQueryClient();

const { data: users, isLoading } = useQuery({
  queryKey: ["users"],
  queryFn: async () => (await api.get("/users/")).data.results,
});

function fail(e: unknown) {
  error.value = apiError(e);
}

const addUser = useMutation({
  mutationFn: () => {
    error.value = "";
    return api.post("/users/", {
      email: email.value,
      username: username.value,
      password: password.value,
      role: role.value,
    });
  },
  onSuccess: () => {
    email.value = "";
    username.value = "";
    password.value = generatePassword();
    queryClient.invalidateQueries({ queryKey: ["users"] });
  },
  onError: fail,
});

const toggleSuspend = useMutation({
  mutationFn: (u: { id: number; is_suspended: boolean }) =>
    api.patch(`/users/${u.id}/`, { is_suspended: !u.is_suspended }),
  onSuccess: () => queryClient.invalidateQueries({ queryKey: ["users"] }),
  onError: fail,
});

const removeUser = useMutation({
  mutationFn: (id: number) => api.delete(`/users/${id}/`),
  onSuccess: () => queryClient.invalidateQueries({ queryKey: ["users"] }),
  onError: fail,
});

function confirmDelete(u: { id: number; email: string }) {
  if (window.confirm(`Supprimer le compte ${u.email} ?`)) {
    removeUser.mutate(u.id);
  }
}

const roles = [
  { value: "super_admin", label: "Super administrateur" },
  { value: "admin", label: "Administrateur" },
  { value: "domain_manager", label: "Gestionnaire de domaine" },
  { value: "user", label: "Utilisateur" },
];
</script>

<template>
  <div class="space-y-6">
    <div class="flex flex-wrap items-center justify-between gap-4">
      <div>
        <h1 class="text-3xl font-bold tracking-tight">Utilisateurs</h1>
        <p class="mt-1 text-sm text-gray-500">Comptes de la plateforme et leurs rôles</p>
      </div>
      <form class="flex gap-2" @submit.prevent="addUser.mutate()">
        <input v-model="username" required placeholder="Identifiant" class="input w-32" />
        <input v-model="email" required type="email" placeholder="email@…" class="input w-44" />
        <PasswordInput v-model="password" auto-generate class="w-56" />
        <select v-model="role" class="input">
          <option v-for="r in roles" :key="r.value" :value="r.value">{{ r.label }}</option>
        </select>
        <button class="btn-primary" type="submit" :disabled="addUser.isPending.value">Créer</button>
      </form>
    </div>

    <p v-if="error" class="animate-fade-up rounded-xl bg-red-50 px-4 py-3 text-sm text-red-600 ring-1 ring-red-200 dark:bg-red-500/10 dark:text-red-400 dark:ring-red-500/20">
      {{ error }}
    </p>

    <p v-if="isLoading" class="text-sm text-gray-500">Chargement…</p>
    <div v-else class="card overflow-x-auto">
      <table class="w-full text-left text-sm">
        <thead class="border-b border-gray-200 bg-white/40 text-xs font-semibold uppercase tracking-wider text-slate-400 dark:border-gray-800 dark:bg-gray-800/40 dark:text-gray-400">
          <tr>
            <th class="px-5 py-3">E-mail</th>
            <th class="px-5 py-3">Identifiant</th>
            <th class="px-5 py-3">Rôle</th>
            <th class="px-5 py-3">Statut</th>
            <th class="px-5 py-3 text-right">Actions</th>
          </tr>
        </thead>
        <tbody class="stagger">
          <tr v-for="u in users ?? []" :key="u.id" class="border-b border-gray-100 transition hover:bg-brand-50/50 dark:border-gray-800 dark:hover:bg-gray-800/40">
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
                {{ roleLabel(u.role) }}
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
            <td class="px-5 py-3.5">
              <div class="flex items-center justify-end gap-1">
                <button
                  class="rounded-lg p-2 text-gray-400 transition hover:bg-amber-50 hover:text-amber-600 dark:hover:bg-amber-600/10"
                  :title="u.is_suspended ? 'Réactiver le compte' : 'Suspendre le compte'"
                  @click="toggleSuspend.mutate(u)"
                >
                  <Play v-if="u.is_suspended" class="h-4 w-4" />
                  <Pause v-else class="h-4 w-4" />
                </button>
                <button
                  class="rounded-lg p-2 text-gray-400 transition hover:bg-red-50 hover:text-red-600 dark:hover:bg-red-600/10"
                  title="Supprimer le compte"
                  @click="confirmDelete(u)"
                >
                  <Trash2 class="h-4 w-4" />
                </button>
              </div>
            </td>
          </tr>
        </tbody>
      </table>
    </div>
  </div>
</template>
