<script setup lang="ts">
import { useQuery } from "@tanstack/vue-query";

import api from "@/services/api";

const { data, isLoading, isError } = useQuery({
  queryKey: ["dashboard"],
  queryFn: async () => (await api.get("/dashboard/")).data,
});
</script>

<template>
  <div class="space-y-6">
    <h1 class="text-2xl font-semibold">Tableau de bord</h1>

    <p v-if="isLoading" class="text-gray-500">Chargement…</p>
    <p v-else-if="isError" class="text-red-600">Impossible de charger les statistiques.</p>

    <div v-else class="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-4">
      <div class="rounded-xl border border-gray-200 bg-white p-5 dark:border-gray-800 dark:bg-gray-900">
        <p class="text-sm text-gray-500">Domaines</p>
        <p class="mt-1 text-3xl font-semibold">{{ data.domains.total }}</p>
        <p class="text-xs text-gray-400">{{ data.domains.active }} actifs · {{ data.domains.suspended }} suspendus</p>
      </div>
      <div class="rounded-xl border border-gray-200 bg-white p-5 dark:border-gray-800 dark:bg-gray-900">
        <p class="text-sm text-gray-500">Boîtes mail</p>
        <p class="mt-1 text-3xl font-semibold">{{ data.mailboxes.total }}</p>
        <p class="text-xs text-gray-400">{{ data.mailboxes.synced }} synchronisées</p>
      </div>
      <div class="rounded-xl border border-gray-200 bg-white p-5 dark:border-gray-800 dark:bg-gray-900">
        <p class="text-sm text-gray-500">Utilisateurs</p>
        <p class="mt-1 text-3xl font-semibold">{{ data.users.total }}</p>
      </div>
      <div class="rounded-xl border border-gray-200 bg-white p-5 dark:border-gray-800 dark:bg-gray-900">
        <p class="text-sm text-gray-500">Moteur Stalwart</p>
        <p class="mt-1 text-lg font-semibold" :class="data.stalwart.ok ? 'text-green-600' : 'text-red-600'">
          {{ data.stalwart.ok ? "En ligne" : "Hors ligne" }}
        </p>
      </div>
    </div>
  </div>
</template>
