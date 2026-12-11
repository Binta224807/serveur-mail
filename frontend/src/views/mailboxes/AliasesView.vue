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
    <div class="flex items-center justify-between">
      <h1 class="text-2xl font-semibold">Alias</h1>
      <form class="flex gap-2" @submit.prevent="addAlias.mutate()">
        <input v-model="address" required type="email" placeholder="info@example.test" class="w-56 rounded-lg border border-gray-300 bg-transparent px-3 py-2 text-sm dark:border-gray-700" />
        <select v-model="mailboxId" required class="rounded-lg border border-gray-300 bg-transparent px-3 py-2 text-sm dark:border-gray-700">
          <option :value="null" disabled>Vers la boîte…</option>
          <option v-for="m in mailboxes ?? []" :key="m.id" :value="m.id">{{ m.address }}</option>
        </select>
        <button class="rounded-lg bg-brand-600 px-4 py-2 text-sm font-medium text-white" type="submit">Créer</button>
      </form>
    </div>

    <p v-if="isLoading" class="text-gray-500">Chargement…</p>
    <table v-else class="w-full text-left text-sm">
      <thead class="border-b border-gray-200 text-gray-500 dark:border-gray-800">
        <tr><th class="py-2">Alias</th><th>Destination</th><th>Actif</th></tr>
      </thead>
      <tbody>
        <tr v-for="a in aliases ?? []" :key="a.id" class="border-b border-gray-100 dark:border-gray-800">
          <td class="py-2 font-medium">{{ a.address }}</td>
          <td>{{ a.mailbox_address }}</td>
          <td>{{ a.is_active ? "Oui" : "Non" }}</td>
        </tr>
      </tbody>
    </table>
  </div>
</template>
