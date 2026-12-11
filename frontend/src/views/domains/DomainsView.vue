<script setup lang="ts">
import { useMutation, useQuery, useQueryClient } from "@tanstack/vue-query";
import { ref } from "vue";

import api from "@/services/api";

const newDomain = ref("");
const queryClient = useQueryClient();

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
        <tr><th class="py-2">Domaine</th><th>Statut</th><th>DNS</th><th></th></tr>
      </thead>
      <tbody>
        <tr
          v-for="d in domains ?? []"
          :key="d.id"
          class="border-b border-gray-100 dark:border-gray-800"
        >
          <td class="py-2 font-medium">{{ d.name }}</td>
          <td>{{ d.status }}</td>
          <td>{{ d.dns_status?.ok === true ? "OK" : d.dns_status?.ok === false ? "Erreur" : "—" }}</td>
          <td class="text-right">
            <button
              class="rounded-lg px-3 py-1 text-brand-600 hover:bg-brand-50 dark:hover:bg-gray-800"
              @click="checkDns.mutate(d.id)"
            >
              Vérifier DNS
            </button>
          </td>
        </tr>
      </tbody>
    </table>
  </div>
</template>
