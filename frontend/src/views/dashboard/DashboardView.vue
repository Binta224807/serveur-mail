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
    <div class="animate-fade-up">
      <h1 class="text-3xl font-bold tracking-tight text-slate-900 dark:text-white">Tableau de bord</h1>
      <p class="mt-1.5 text-sm font-medium text-slate-500">Vue d'ensemble de la plateforme de messagerie</p>
    </div>

    <div v-if="isLoading" class="grid grid-cols-1 gap-5 sm:grid-cols-2 xl:grid-cols-4">
      <div v-for="i in 4" :key="i" class="card h-32 animate-pulse" />
    </div>
    <p v-else-if="isError" class="animate-fade-up rounded-2xl bg-red-50 px-5 py-4 text-sm font-medium text-red-600 ring-1 ring-red-100 dark:bg-red-500/10 dark:text-red-400 dark:ring-red-500/20">
      Impossible de charger les statistiques.
    </p>

    <div v-else class="stagger grid grid-cols-1 gap-5 sm:grid-cols-2 xl:grid-cols-4">
      <div class="card card-hover p-6">
        <div class="flex items-center justify-between">
          <p class="text-sm font-semibold text-slate-500">Domaines</p>
          <div class="flex h-11 w-11 items-center justify-center rounded-2xl bg-gradient-to-br from-brand-400 to-brand-600 text-white shadow-glow">
            <Globe class="h-5 w-5" />
          </div>
        </div>
        <p class="mt-3 text-4xl font-bold tracking-tight text-slate-900 dark:text-white">{{ data.domains.total }}</p>
        <p class="mt-1.5 text-xs font-medium text-slate-400">{{ data.domains.active }} actifs · {{ data.domains.suspended }} suspendus</p>
      </div>

      <div class="card card-hover p-6">
        <div class="flex items-center justify-between">
          <p class="text-sm font-semibold text-slate-500">Boîtes mail</p>
          <div class="flex h-11 w-11 items-center justify-center rounded-2xl bg-gradient-to-br from-violet-400 to-violet-600 text-white shadow-[0_4px_16px_rgb(139_92_246/0.35)]">
            <Mail class="h-5 w-5" />
          </div>
        </div>
        <p class="mt-3 text-4xl font-bold tracking-tight text-slate-900 dark:text-white">{{ data.mailboxes.total }}</p>
        <p class="mt-1.5 text-xs font-medium text-slate-400">
          {{ data.mailboxes.synced }} synchronisées · {{ data.mailboxes.suspended }} suspendues
        </p>
      </div>

      <div class="card card-hover p-6">
        <div class="flex items-center justify-between">
          <p class="text-sm font-semibold text-slate-500">Utilisateurs</p>
          <div class="flex h-11 w-11 items-center justify-center rounded-2xl bg-gradient-to-br from-amber-400 to-orange-500 text-white shadow-[0_4px_16px_rgb(251_146_60/0.35)]">
            <Users class="h-5 w-5" />
          </div>
        </div>
        <p class="mt-3 text-4xl font-bold tracking-tight text-slate-900 dark:text-white">{{ data.users?.total ?? "—" }}</p>
        <p class="mt-1.5 text-xs font-medium text-slate-400">Comptes de la plateforme</p>
      </div>

      <div class="card card-hover p-6">
        <div class="flex items-center justify-between">
          <p class="text-sm font-semibold text-slate-500">Moteur Stalwart</p>
          <div
            class="flex h-11 w-11 items-center justify-center rounded-2xl text-white"
            :class="data.stalwart.ok
              ? 'bg-gradient-to-br from-emerald-400 to-green-600 shadow-[0_4px_16px_rgb(16_185_129/0.35)]'
              : 'bg-gradient-to-br from-red-400 to-rose-600 shadow-[0_4px_16px_rgb(244_63_94/0.35)]'"
          >
            <Activity class="h-5 w-5" />
          </div>
        </div>
        <p
          class="mt-3 flex items-center gap-2.5 text-xl font-bold"
          :class="data.stalwart.ok ? 'text-emerald-600 dark:text-emerald-400' : 'text-red-600 dark:text-red-400'"
        >
          <span
            v-if="data.stalwart.ok"
            class="animate-pulse-dot inline-block h-2.5 w-2.5 rounded-full bg-emerald-500"
          />
          <XCircle v-else class="h-5 w-5" />
          {{ data.stalwart.ok ? "En ligne" : "Hors ligne" }}
        </p>
        <p class="mt-1.5 text-xs font-medium text-slate-400">
          {{ data.stalwart.ok ? `${data.stalwart.capabilities?.length ?? 0} capacités JMAP` : "Vérifier le service" }}
        </p>
      </div>
    </div>
  </div>
</template>
