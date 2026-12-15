<script setup lang="ts">
import { useMutation, useQuery, useQueryClient } from "@tanstack/vue-query";
import { BadgeCheck, ChevronDown, ChevronUp, CircleCheck, CircleAlert } from "@lucide/vue";
import { ref } from "vue";

import api from "@/services/api";

const newDomain = ref("");
const queryClient = useQueryClient();
const expandedId = ref<number | null>(null);
const instructions = ref<Record<string, unknown> | null>(null);

const { data: domains, isLoading } = useQuery({
  queryKey: ["domains"],
  queryFn: async () => (await api.get("/domains/")).data.results,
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

async function toggleInstructions(id: number) {
  if (expandedId.value === id) {
    expandedId.value = null;
    return;
  }
  expandedId.value = id;
  instructions.value = null;
  instructions.value = (
    await api.get(`/domains/${id}/dns_instructions/`)
  ).data;
}
</script>

<template>
  <div class="space-y-6">
    <div class="flex flex-wrap items-center justify-between gap-4">
      <div>
        <h1 class="text-2xl font-semibold tracking-tight">Domaines</h1>
        <p class="mt-1 text-sm text-gray-500">Domaines hébergés sur la plateforme</p>
      </div>
      <form class="flex gap-2" @submit.prevent="addDomain.mutate(newDomain)">
        <input v-model="newDomain" placeholder="example.test" class="input w-56" />
        <button class="btn-primary" type="submit">Ajouter</button>
      </form>
    </div>

    <p v-if="isLoading" class="text-sm text-gray-500">Chargement…</p>
    <div v-else class="card overflow-hidden">
      <table class="w-full text-left text-sm">
        <thead class="border-b border-gray-200 bg-gray-50/60 text-xs font-medium uppercase tracking-wide text-gray-500 dark:border-gray-800 dark:bg-gray-800/40 dark:text-gray-400">
          <tr>
            <th class="px-5 py-3">Domaine</th>
            <th class="px-5 py-3">Statut</th>
            <th class="px-5 py-3">Propriété</th>
            <th class="px-5 py-3">DNS</th>
            <th class="px-5 py-3 text-right">Actions</th>
          </tr>
        </thead>
        <tbody class="stagger">
          <template v-for="d in domains ?? []" :key="d.id">
            <tr class="border-b border-gray-100 transition hover:bg-gray-50/60 dark:border-gray-800 dark:hover:bg-gray-800/40">
              <td class="px-5 py-3.5 font-medium">
                {{ d.name }}
                <span v-if="d.is_service_domain" class="badge ml-2 bg-brand-50 text-brand-700 dark:bg-brand-600/10 dark:text-brand-400">
                  domaine du service
                </span>
              </td>
              <td class="px-5 py-3.5">
                <span
                  class="badge"
                  :class="d.status === 'active'
                    ? 'bg-green-50 text-green-700 dark:bg-green-600/10 dark:text-green-400'
                    : 'bg-amber-50 text-amber-700 dark:bg-amber-600/10 dark:text-amber-400'"
                >
                  {{ d.status }}
                </span>
              </td>
              <td class="px-5 py-3.5">
                <span
                  class="badge"
                  :class="d.is_verified
                    ? 'bg-green-50 text-green-700 dark:bg-green-600/10 dark:text-green-400'
                    : 'bg-gray-100 text-gray-500 dark:bg-gray-800 dark:text-gray-400'"
                >
                  <BadgeCheck v-if="d.is_verified" class="h-3.5 w-3.5" />
                  {{ d.is_verified ? "Vérifié" : "Non vérifié" }}
                </span>
              </td>
              <td class="px-5 py-3.5">
                <CircleCheck v-if="d.dns_status?.ok === true" class="h-4 w-4 text-green-600" />
                <CircleAlert v-else-if="d.dns_status?.ok === false" class="h-4 w-4 text-red-500" />
                <span v-else class="text-gray-400">—</span>
              </td>
              <td class="px-5 py-3.5 text-right">
                <button
                  v-if="!d.is_verified"
                  class="rounded-lg px-3 py-1 text-sm font-medium text-brand-600 transition hover:bg-brand-50 dark:hover:bg-gray-800"
                  @click="verify.mutate(d.id)"
                >
                  Vérifier
                </button>
                <button
                  class="rounded-lg px-3 py-1 text-sm font-medium text-brand-600 transition hover:bg-brand-50 dark:hover:bg-gray-800"
                  @click="checkDns.mutate(d.id)"
                >
                  Vérifier DNS
                </button>
                <button
                  class="inline-flex items-center gap-1 rounded-lg px-3 py-1 text-sm font-medium text-gray-500 transition hover:bg-gray-100 dark:hover:bg-gray-800"
                  @click="toggleInstructions(d.id)"
                >
                  DNS
                  <ChevronUp v-if="expandedId === d.id" class="h-3.5 w-3.5" />
                  <ChevronDown v-else class="h-3.5 w-3.5" />
                </button>
              </td>
            </tr>
            <tr v-if="expandedId === d.id" class="border-b border-gray-100 dark:border-gray-800">
              <td colspan="5" class="animate-fade-in bg-gray-50/80 px-5 py-4 dark:bg-gray-800/40">
                <p class="mb-2 text-xs font-medium text-gray-500">
                  Enregistrements à publier chez le registrar :
                </p>
                <pre v-if="instructions" class="overflow-x-auto rounded-lg bg-white p-4 text-xs text-gray-700 ring-1 ring-gray-200 dark:bg-gray-900 dark:text-gray-300 dark:ring-gray-700">{{ JSON.stringify(instructions, null, 2) }}</pre>
                <p v-else class="text-xs text-gray-400">Chargement…</p>
              </td>
            </tr>
          </template>
        </tbody>
      </table>
    </div>
  </div>
</template>
