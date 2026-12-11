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
</script>

<template>
  <div class="space-y-6">
    <div class="flex items-center justify-between">
      <h1 class="text-2xl font-semibold">Utilisateurs</h1>
      <form class="flex gap-2" @submit.prevent="addUser.mutate()">
        <input v-model="username" required placeholder="Identifiant" class="w-32 rounded-lg border border-gray-300 bg-transparent px-3 py-2 text-sm dark:border-gray-700" />
        <input v-model="email" required type="email" placeholder="email@…" class="w-44 rounded-lg border border-gray-300 bg-transparent px-3 py-2 text-sm dark:border-gray-700" />
        <input v-model="password" required type="password" placeholder="Mot de passe" class="w-36 rounded-lg border border-gray-300 bg-transparent px-3 py-2 text-sm dark:border-gray-700" />
        <select v-model="role" class="rounded-lg border border-gray-300 bg-transparent px-3 py-2 text-sm dark:border-gray-700">
          <option v-for="r in roles" :key="r.value" :value="r.value">{{ r.label }}</option>
        </select>
        <button class="rounded-lg bg-brand-600 px-4 py-2 text-sm font-medium text-white" type="submit">Créer</button>
      </form>
    </div>

    <p v-if="isLoading" class="text-gray-500">Chargement…</p>
    <table v-else class="w-full text-left text-sm">
      <thead class="border-b border-gray-200 text-gray-500 dark:border-gray-800">
        <tr><th class="py-2">E-mail</th><th>Identifiant</th><th>Rôle</th><th>Statut</th></tr>
      </thead>
      <tbody>
        <tr v-for="u in users ?? []" :key="u.id" class="border-b border-gray-100 dark:border-gray-800">
          <td class="py-2 font-medium">{{ u.email }}</td>
          <td>{{ u.username }}</td>
          <td>{{ u.role }}</td>
          <td>{{ u.is_suspended ? "Suspendu" : u.is_active ? "Actif" : "Inactif" }}</td>
        </tr>
      </tbody>
    </table>
  </div>
</template>
