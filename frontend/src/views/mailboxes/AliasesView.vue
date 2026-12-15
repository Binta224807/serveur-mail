<script setup lang="ts">
import { useMutation, useQuery, useQueryClient } from "@tanstack/vue-query";
import { ref } from "vue";

import api from "@/services/api";

const address = ref("");
const mailboxId = ref<number | null>(null);
const queryClient = useQueryClient();

const { data: mailboxes } = useQuery({
  queryKey: ["mailboxes"],
  queryFn: async () => (await api.get("/mailboxes/")).data.results,
});

const { data: aliases, isLoading } = useQuery({
  queryKey: ["aliases"],
  queryFn: async () => (await api.get("/aliases/")).data.results,
});

const addAlias = useMutation({
  mutationFn: () => api.post("/aliases/", { address: address.value, mailbox: mailboxId.value }),
  onSuccess: () => {
    address.value = "";
    queryClient.invalidateQueries({ queryKey: ["aliases"] });
  },
});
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
        <button class="btn-primary" type="submit">Créer</button>
      </form>
    </div>

    <p v-if="isLoading" class="text-sm text-gray-500">Chargement…</p>
    <div v-else class="card overflow-hidden">
      <table class="w-full text-left text-sm">
        <thead class="border-b border-gray-200 bg-gray-50/60 text-xs font-medium uppercase tracking-wide text-gray-500 dark:border-gray-800 dark:bg-gray-800/40 dark:text-gray-400">
          <tr>
            <th class="px-5 py-3">Alias</th>
            <th class="px-5 py-3">Destination</th>
            <th class="px-5 py-3">Actif</th>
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
          </tr>
        </tbody>
      </table>
    </div>
  </div>
</template>
