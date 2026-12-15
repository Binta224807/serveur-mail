<script setup lang="ts">
import { useMutation, useQuery, useQueryClient } from "@tanstack/vue-query";
import { Pause, Play, Trash2 } from "@lucide/vue";
import { ref } from "vue";

import api, { apiError } from "@/services/api";

const address = ref("");
const mailboxId = ref<number | null>(null);
const error = ref("");
const queryClient = useQueryClient();

const { data: mailboxes } = useQuery({
  queryKey: ["mailboxes"],
  queryFn: async () => (await api.get("/mailboxes/")).data.results,
});

const { data: aliases, isLoading } = useQuery({
  queryKey: ["aliases"],
  queryFn: async () => (await api.get("/aliases/")).data.results,
});

function fail(e: unknown) {
  error.value = apiError(e);
}

const addAlias = useMutation({
  mutationFn: () => {
    error.value = "";
    return api.post("/aliases/", { address: address.value, mailbox: mailboxId.value });
  },
  onSuccess: () => {
    address.value = "";
    queryClient.invalidateQueries({ queryKey: ["aliases"] });
  },
  onError: fail,
});

const toggleActive = useMutation({
  mutationFn: (a: { id: number; is_active: boolean }) =>
    api.patch(`/aliases/${a.id}/`, { is_active: !a.is_active }),
  onSuccess: () => queryClient.invalidateQueries({ queryKey: ["aliases"] }),
  onError: fail,
});

const removeAlias = useMutation({
  mutationFn: (id: number) => api.delete(`/aliases/${id}/`),
  onSuccess: () => queryClient.invalidateQueries({ queryKey: ["aliases"] }),
  onError: fail,
});

function confirmDelete(a: { id: number; address: string }) {
  if (window.confirm(`Supprimer l'alias ${a.address} ?`)) {
    removeAlias.mutate(a.id);
  }
}
</script>

<template>
  <div class="space-y-6">
    <div class="flex flex-wrap items-center justify-between gap-4">
      <div>
        <h1 class="text-2xl font-semibold tracking-tight">Alias</h1>
        <p class="mt-1 text-sm text-gray-500">Adresses redirigées vers des boîtes existantes</p>
      </div>
      <form class="flex gap-2" @submit.prevent="addAlias.mutate()">
        <input v-model="address" required type="email" placeholder="info@example.test" class="input w-56" />
        <select v-model="mailboxId" required class="input">
          <option :value="null" disabled>Vers la boîte…</option>
          <option v-for="m in mailboxes ?? []" :key="m.id" :value="m.id">{{ m.address }}</option>
        </select>
        <button class="btn-primary" type="submit" :disabled="addAlias.isPending.value">Créer</button>
      </form>
    </div>

    <p v-if="error" class="animate-fade-up rounded-xl bg-red-50 px-4 py-3 text-sm text-red-600 ring-1 ring-red-200 dark:bg-red-500/10 dark:text-red-400 dark:ring-red-500/20">
      {{ error }}
    </p>

    <p v-if="isLoading" class="text-sm text-gray-500">Chargement…</p>
    <div v-else class="card overflow-hidden">
      <table class="w-full text-left text-sm">
        <thead class="border-b border-gray-200 bg-gray-50/60 text-xs font-medium uppercase tracking-wide text-gray-500 dark:border-gray-800 dark:bg-gray-800/40 dark:text-gray-400">
          <tr>
            <th class="px-5 py-3">Alias</th>
            <th class="px-5 py-3">Destination</th>
            <th class="px-5 py-3">Actif</th>
            <th class="px-5 py-3 text-right">Actions</th>
          </tr>
        </thead>
        <tbody class="stagger">
          <tr v-for="a in aliases ?? []" :key="a.id" class="border-b border-gray-100 transition hover:bg-gray-50/60 dark:border-gray-800 dark:hover:bg-gray-800/40">
            <td class="px-5 py-3.5 font-medium">{{ a.address }}</td>
            <td class="px-5 py-3.5 text-gray-600 dark:text-gray-300">{{ a.mailbox_address }}</td>
            <td class="px-5 py-3.5">
              <span
                class="badge"
                :class="a.is_active
                  ? 'bg-green-50 text-green-700 dark:bg-green-600/10 dark:text-green-400'
                  : 'bg-gray-100 text-gray-500 dark:bg-gray-800 dark:text-gray-400'"
              >
                {{ a.is_active ? "Oui" : "Non" }}
              </span>
            </td>
            <td class="px-5 py-3.5">
              <div class="flex items-center justify-end gap-1">
                <button
                  class="rounded-lg p-2 text-gray-400 transition hover:bg-amber-50 hover:text-amber-600 dark:hover:bg-amber-600/10"
                  :title="a.is_active ? 'Désactiver l\u2019alias' : 'Réactiver l\u2019alias'"
                  @click="toggleActive.mutate(a)"
                >
                  <Pause v-if="a.is_active" class="h-4 w-4" />
                  <Play v-else class="h-4 w-4" />
                </button>
                <button
                  class="rounded-lg p-2 text-gray-400 transition hover:bg-red-50 hover:text-red-600 dark:hover:bg-red-600/10"
                  title="Supprimer l'alias"
                  @click="confirmDelete(a)"
                >
                  <Trash2 class="h-4 w-4" />
                </button>
              </div>
            </td>
          </tr>
        </tbody>
      </table>
      <p v-if="!(aliases ?? []).length" class="px-5 py-8 text-center text-sm text-gray-400">
        Aucun alias — créez-en un ci-dessus.
      </p>
    </div>
  </div>
</template>
