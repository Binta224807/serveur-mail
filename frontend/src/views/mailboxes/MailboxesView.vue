<script setup lang="ts">
import { useMutation, useQuery, useQueryClient } from "@tanstack/vue-query";
import { ref } from "vue";

import api from "@/services/api";

const localPart = ref("");
const domainId = ref<number | null>(null);
const password = ref("");
const queryClient = useQueryClient();

const { data: domains } = useQuery({
  queryKey: ["domains"],
  queryFn: async () => (await api.get("/domains/")).data.results,
});

const { data: mailboxes, isLoading } = useQuery({
  queryKey: ["mailboxes"],
  queryFn: async () => (await api.get("/mailboxes/")).data.results,
});

const addMailbox = useMutation({
  mutationFn: () =>
    api.post("/mailboxes/", {
      local_part: localPart.value,
      domain: domainId.value,
      password: password.value,
    }),
  onSuccess: () => {
    localPart.value = "";
    password.value = "";
    queryClient.invalidateQueries({ queryKey: ["mailboxes"] });
  },
});
</script>

<template>
  <div class="space-y-6">
    <div class="flex items-center justify-between">
      <h1 class="text-2xl font-semibold">Boîtes mail</h1>
      <form class="flex gap-2" @submit.prevent="addMailbox.mutate()">
        <input
          v-model="localPart"
          placeholder="alice"
          class="w-36 rounded-lg border border-gray-300 bg-transparent px-3 py-2 text-sm dark:border-gray-700"
        />
        <select
          v-model="domainId"
          required
          class="rounded-lg border border-gray-300 bg-transparent px-3 py-2 text-sm dark:border-gray-700"
        >
          <option :value="null" disabled>@domaine</option>
          <option v-for="d in domains ?? []" :key="d.id" :value="d.id">@{{ d.name }}</option>
        </select>
        <input
          v-model="password"
          type="password"
          placeholder="Mot de passe"
          class="w-44 rounded-lg border border-gray-300 bg-transparent px-3 py-2 text-sm dark:border-gray-700"
        />
        <button class="rounded-lg bg-brand-600 px-4 py-2 text-sm font-medium text-white" type="submit">
          Créer
        </button>
      </form>
    </div>

    <p v-if="isLoading" class="text-gray-500">Chargement…</p>
    <table v-else class="w-full text-left text-sm">
      <thead class="border-b border-gray-200 text-gray-500 dark:border-gray-800">
        <tr><th class="py-2">Adresse</th><th>Statut</th><th>Synchro</th></tr>
      </thead>
      <tbody>
        <tr
          v-for="m in mailboxes ?? []"
          :key="m.id"
          class="border-b border-gray-100 dark:border-gray-800"
        >
          <td class="py-2 font-medium">{{ m.address }}</td>
          <td>{{ m.status }}</td>
          <td>{{ m.stalwart_synced ? "✓" : "…" }}</td>
        </tr>
      </tbody>
    </table>
  </div>
</template>
