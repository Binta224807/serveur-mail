<script setup lang="ts">
import { useQuery } from "@tanstack/vue-query";
import { Activity, Globe, Mail, Users, XCircle } from "@lucide/vue";

import api from "@/services/api";

const { data, isLoading, isError } = useQuery({
  queryKey: ["dashboard"],
  queryFn: async () => (await api.get("/dashboard/")).data,
});
</script>

<template>
  <div class="space-y-8">
    <div>
      <h1 class="text-2xl font-semibold tracking-tight">Tableau de bord</h1>
      <p class="mt-1 text-sm text-gray-500">Vue d'ensemble de la plateforme de messagerie</p>
    </div>

    <div v-if="isLoading" class="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-4">
      <div v-for="i in 4" :key="i" class="card h-28 animate-pulse bg-gray-100 dark:bg-gray-800/60" />
    </div>
    <p v-else-if="isError" class="animate-fade-up rounded-xl bg-red-50 px-4 py-3 text-sm text-red-600 ring-1 ring-red-200 dark:bg-red-500/10 dark:text-red-400 dark:ring-red-500/20">
      Impossible de charger les statistiques.
    </p>

    <div v-else class="stagger grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-4">
      <div class="card card-hover p-5">
        <div class="flex items-center justify-between">
          <p class="text-sm font-medium text-gray-500">Domaines</p>
          <div class="flex h-9 w-9 items-center justify-center rounded-lg bg-brand-50 text-brand-600 dark:bg-brand-600/10 dark:text-brand-500">
            <Globe class="h-5 w-5" />
          </div>
        </div>
        <p class="mt-2 text-3xl font-semibold tracking-tight">{{ data.domains.total }}</p>
        <p class="mt-1 text-xs text-gray-400">{{ data.domains.active }} actifs · {{ data.domains.suspended }} suspendus</p>
      </div>

      <div class="card card-hover p-5">
        <div class="flex items-center justify-between">
          <p class="text-sm font-medium text-gray-500">Boîtes mail</p>
          <div class="flex h-9 w-9 items-center justify-center rounded-lg bg-violet-50 text-violet-600 dark:bg-violet-600/10 dark:text-violet-400">
            <Mail class="h-5 w-5" />
          </div>
        </div>
        <p class="mt-2 text-3xl font-semibold tracking-tight">{{ data.mailboxes.total }}</p>
        <p class="mt-1 text-xs text-gray-400">
          {{ data.mailboxes.synced }} synchronisées · {{ data.mailboxes.suspended }} suspendues
        </p>
      </div>

      <div class="card card-hover p-5">
        <div class="flex items-center justify-between">
          <p class="text-sm font-medium text-gray-500">Utilisateurs</p>
          <div class="flex h-9 w-9 items-center justify-center rounded-lg bg-amber-50 text-amber-600 dark:bg-amber-600/10 dark:text-amber-400">
            <Users class="h-5 w-5" />
          </div>
        </div>
        <p class="mt-2 text-3xl font-semibold tracking-tight">{{ data.users?.total ?? "—" }}</p>
        <p class="mt-1 text-xs text-gray-400">Comptes de la plateforme</p>
      </div>

      <div class="card card-hover p-5">
        <div class="flex items-center justify-between">
          <p class="text-sm font-medium text-gray-500">Moteur Stalwart</p>
          <div
            class="flex h-9 w-9 items-center justify-center rounded-lg"
            :class="data.stalwart.ok
              ? 'bg-green-50 text-green-600 dark:bg-green-600/10 dark:text-green-400'
              : 'bg-red-50 text-red-600 dark:bg-red-600/10 dark:text-red-400'"
          >
            <Activity class="h-5 w-5" />
          </div>
        </div>
        <p
          class="mt-2 flex items-center gap-2 text-lg font-semibold"
          :class="data.stalwart.ok ? 'text-green-600 dark:text-green-400' : 'text-red-600 dark:text-red-400'"
        >
          <span
            v-if="data.stalwart.ok"
            class="animate-pulse-dot inline-block h-2 w-2 rounded-full bg-green-500"
          />
          <XCircle v-else class="h-5 w-5" />
          {{ data.stalwart.ok ? "En ligne" : "Hors ligne" }}
        </p>
        <p class="mt-1 text-xs text-gray-400">
          {{ data.stalwart.ok ? `${data.stalwart.capabilities?.length ?? 0} capacités JMAP` : "Vérifier le service" }}
        </p>
      </div>
    </div>
  </div>
</template>
