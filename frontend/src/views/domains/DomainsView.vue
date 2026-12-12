<script setup lang="ts">
import { useMutation, useQuery, useQueryClient } from "@tanstack/vue-query";
import { ref } from "vue";

import api from "@/services/api";

const newDomain = ref("");
const queryClient = useQueryClient();
const expandedId = ref<number | null>(null);

const { data: domains, isLoading } = useQuery({
  queryKey: ["domains"],
  queryFn: async () => (await api.get("/domains/")).data.results,
});

const { data: instructions } = useQuery({
  queryKey: ["dns-instructions", expandedId],
  queryFn: async () =>
    expandedId.value
      ? (await api.get(`/domains/${expandedId.value}/dns_instructions/`)).data
      : null,
  enabled: () => expandedId.value != null,
});

const addDomain = useMutation({
  mutationFn: (name: string) => api.post("/domains/", { name }),
  onSuccess: () => {
    newDomain.value = "";
    queryClient.invalidateQueries({ queryKey: ["domains"] });
  },
});

const checkDns = useMutation({
  mutationFn: (id: number) => api.post(`/domains/${id}/check_dns/`),
  onSuccess: () => queryClient.invalidateQueries({ queryKey: ["domains"] }),
});

const verify = useMutation({
  mutationFn: (id: number) => api.post(`/domains/${id}/verify/`),
  onSuccess: () => queryClient.invalidateQueries({ queryKey: ["domains"] }),
});

function toggleInstructions(id: number) {
  expandedId.value = expandedId.value === id ? null : id;
}
</script>

<template>
  <div class="space-y-6">
    <div class="flex items-center justify-between">
      <h1 class="text-2xl font-semibold">Domaines</h1>
      <form class="flex gap-2" @submit.prevent="addDomain.mutate(newDomain)">
        <input
          v-model="newDomain"
          placeholder="example.test"
          class="rounded-lg border border-gray-300 bg-transparent px-3 py-2 text-sm dark:border-gray-700"
        />
        <button class="rounded-lg bg-brand-600 px-4 py-2 text-sm font-medium text-white" type="submit">
          Ajouter
        </button>
      </form>
    </div>

    <p v-if="isLoading" class="text-gray-500">Chargement…</p>
    <table v-else class="w-full text-left text-sm">
      <thead class="border-b border-gray-200 text-gray-500 dark:border-gray-800">
        <tr>
          <th class="py-2">Domaine</th>
          <th>Statut</th>
          <th>Propriété</th>
          <th>DNS</th>
          <th></th>
        </tr>
      </thead>
      <tbody>
        <template v-for="d in domains ?? []" :key="d.id">
          <tr class="border-b border-gray-100 dark:border-gray-800">
            <td class="py-2 font-medium">
              {{ d.name }}
              <span
                v-if="d.is_service_domain"
                class="ml-2 rounded-full bg-brand-50 px-2 py-0.5 text-xs text-brand-700 dark:bg-gray-800 dark:text-gray-300"
              >
                domaine du service
              </span>
            </td>
            <td>{{ d.status }}</td>
            <td>
              <span
                :class="d.is_verified ? 'text-green-600' : 'text-amber-600'"
                class="text-xs font-medium"
              >
                {{ d.is_verified ? "Vérifié" : "Non vérifié" }}
              </span>
            </td>
            <td>{{ d.dns_status?.ok === true ? "OK" : d.dns_status?.ok === false ? "Erreur" : "—" }}</td>
            <td class="text-right">
              <button
                v-if="!d.is_verified"
                class="rounded-lg px-3 py-1 text-brand-600 hover:bg-brand-50 dark:hover:bg-gray-800"
                @click="verify.mutate(d.id)"
              >
                Vérifier
              </button>
              <button
                class="rounded-lg px-3 py-1 text-brand-600 hover:bg-brand-50 dark:hover:bg-gray-800"
                @click="checkDns.mutate(d.id)"
              >
                Vérifier DNS
              </button>
              <button
                class="rounded-lg px-3 py-1 text-gray-500 hover:bg-gray-100 dark:hover:bg-gray-800"
                @click="toggleInstructions(d.id)"
              >
                DNS
              </button>
            </td>
          </tr>
          <tr v-if="expandedId === d.id" class="border-b border-gray-100 dark:border-gray-800">
            <td colspan="5" class="bg-gray-50 px-4 py-3 dark:bg-gray-800/50">
              <p class="mb-2 text-xs font-medium text-gray-500">
                Enregistrements à publier chez le registrar :
              </p>
              <pre v-if="instructions" class="overflow-x-auto text-xs text-gray-700 dark:text-gray-300">{{ JSON.stringify(instructions, null, 2) }}</pre>
              <p v-else class="text-xs text-gray-400">Chargement…</p>
            </td>
          </tr>
        </template>
      </tbody>
    </table>
  </div>
</template>
