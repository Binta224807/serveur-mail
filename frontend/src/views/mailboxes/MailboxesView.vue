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
    <div class="flex flex-wrap items-center justify-between gap-4">
      <div>
        <h1 class="text-2xl font-semibold tracking-tight">Boîtes mail</h1>
        <p class="mt-1 text-sm text-gray-500">Comptes de messagerie synchronisés avec Stalwart</p>
      </div>
      <form class="flex gap-2" @submit.prevent="addMailbox.mutate()">
        <input v-model="localPart" placeholder="alice" class="input w-36" />
        <select v-model="domainId" required class="input">
          <option :value="null" disabled>@domaine</option>
          <option v-for="d in domains ?? []" :key="d.id" :value="d.id">@{{ d.name }}</option>
        </select>
        <input v-model="password" type="password" placeholder="Mot de passe" class="input w-44" />
        <button class="btn-primary" type="submit">Créer</button>
      </form>
    </div>

    <p v-if="isLoading" class="text-sm text-gray-500">Chargement…</p>
    <div v-else class="card overflow-hidden">
      <table class="w-full text-left text-sm">
        <thead class="border-b border-gray-200 bg-gray-50/60 text-xs font-medium uppercase tracking-wide text-gray-500 dark:border-gray-800 dark:bg-gray-800/40 dark:text-gray-400">
          <tr>
            <th class="px-5 py-3">Adresse</th>
            <th class="px-5 py-3">Statut</th>
            <th class="px-5 py-3">Synchro</th>
          </tr>
        </thead>
        <tbody class="stagger">
          <tr
            v-for="m in mailboxes ?? []"
            :key="m.id"
            class="border-b border-gray-100 transition hover:bg-gray-50/60 dark:border-gray-800 dark:hover:bg-gray-800/40"
          >
            <td class="px-5 py-3.5 font-medium">{{ m.address }}</td>
            <td class="px-5 py-3.5">
              <span
                class="badge"
                :class="m.status === 'active'
                  ? 'bg-green-50 text-green-700 dark:bg-green-600/10 dark:text-green-400'
                  : 'bg-amber-50 text-amber-700 dark:bg-amber-600/10 dark:text-amber-400'"
              >
                {{ m.status }}
              </span>
            </td>
            <td class="px-5 py-3.5">
              <span v-if="m.stalwart_synced" class="font-medium text-green-600" title="Synchronisé avec Stalwart">✓</span>
              <span v-else class="text-gray-400">…</span>
            </td>
          </tr>
        </tbody>
      </table>
    </div>
  </div>
</template>
