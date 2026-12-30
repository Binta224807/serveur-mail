<script setup lang="ts">
import { useMutation, useQuery, useQueryClient } from "@tanstack/vue-query";
import { KeyRound, Pause, Play, RefreshCw, Trash2 } from "@lucide/vue";
import { ref } from "vue";

import api, { apiError } from "@/services/api";

const localPart = ref("");
const domainId = ref<number | null>(null);
const password = ref("");
const error = ref("");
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
  mutationFn: () => {
    error.value = "";
    // Tolère la saisie d'une adresse complète : « alice@example.test » → « alice »
    const local = localPart.value.split("@")[0].trim();
    return api.post("/mailboxes/", {
      local_part: local,
      domain: domainId.value,
      password: password.value,
    });
  },
  onSuccess: () => {
    localPart.value = "";
    password.value = "";
    queryClient.invalidateQueries({ queryKey: ["mailboxes"] });
  },
  onError: (e) => {
    error.value = apiError(e, "Création impossible.");
  },
});

const action = useMutation({
  mutationFn: async ({ id, op }: { id: number; op: "suspend" | "activate" | "delete" }) => {
    error.value = "";
    if (op === "delete") return api.delete(`/mailboxes/${id}/`);
    return api.post(`/mailboxes/${id}/${op}/`);
  },
  onSuccess: () => queryClient.invalidateQueries({ queryKey: ["mailboxes"] }),
  onError: (e) => {
    error.value = apiError(e);
  },
});

const resync = useMutation({
  mutationFn: (id: number) => api.post(`/mailboxes/${id}/resync/`),
  onSuccess: () => queryClient.invalidateQueries({ queryKey: ["mailboxes"] }),
  onError: (e) => {
    error.value = apiError(e, "Resynchronisation impossible.");
  },
});

const resetPassword = useMutation({
  mutationFn: (id: number) => {
    const pwd = window.prompt("Nouveau mot de passe de la boîte :");
    if (!pwd) return Promise.reject(new Error("cancelled"));
    if (pwd.length < 12) return Promise.reject(new Error("Mot de passe : 12 caractères minimum."));
    return api.post(`/mailboxes/${id}/reset_password/`, { password: pwd });
  },
  onError: (e) => {
    if (e instanceof Error && e.message === "cancelled") return;
    error.value = apiError(e, e instanceof Error ? e.message : "Échec de la réinitialisation.");
  },
});

function confirmDelete(address: string, id: number) {
  if (window.confirm(`Supprimer définitivement ${address} ?\nLe compte sera aussi supprimé de Stalwart.`)) {
    action.mutate({ id, op: "delete" });
  }
}
</script>

<template>
  <div class="space-y-6">
    <div class="flex flex-wrap items-center justify-between gap-4">
      <div>
        <h1 class="text-3xl font-bold tracking-tight">Boîtes mail</h1>
        <p class="mt-1 text-sm text-gray-500">Comptes de messagerie synchronisés avec Stalwart</p>
      </div>
      <form class="flex gap-2" @submit.prevent="addMailbox.mutate()">
        <input v-model="localPart" placeholder="alice ou alice@example.test" class="input w-52" required />
        <select v-model="domainId" required class="input">
          <option :value="null" disabled>@domaine</option>
          <option v-for="d in domains ?? []" :key="d.id" :value="d.id">@{{ d.name }}</option>
        </select>
        <input
          v-model="password"
          type="password"
          placeholder="Mot de passe (12 caractères min.)"
          minlength="12"
          class="input w-52"
          required
        />
        <button class="btn-primary" type="submit" :disabled="addMailbox.isPending.value">Créer</button>
      </form>
    </div>

    <p v-if="error" class="animate-fade-up rounded-xl bg-red-50 px-4 py-3 text-sm text-red-600 ring-1 ring-red-200 dark:bg-red-500/10 dark:text-red-400 dark:ring-red-500/20">
      {{ error }}
    </p>

    <p v-if="isLoading" class="text-sm text-gray-500">Chargement…</p>
    <div v-else class="card overflow-x-auto">
      <table class="w-full text-left text-sm">
        <thead class="border-b border-gray-200 bg-white/40 text-xs font-semibold uppercase tracking-wider text-slate-400 dark:border-gray-800 dark:bg-gray-800/40 dark:text-gray-400">
          <tr>
            <th class="px-5 py-3">Adresse</th>
            <th class="px-5 py-3">Statut</th>
            <th class="px-5 py-3">Synchro</th>
            <th class="px-5 py-3 text-right">Actions</th>
          </tr>
        </thead>
        <tbody class="stagger">
          <tr
            v-for="m in mailboxes ?? []"
            :key="m.id"
            class="border-b border-gray-100 transition hover:bg-brand-50/50 dark:border-gray-800 dark:hover:bg-gray-800/40"
          >
            <td class="px-5 py-3.5">
              <p class="font-medium">{{ m.address }}</p>
              <p v-if="m.sync_error" class="mt-0.5 max-w-xs truncate text-xs text-red-500" :title="m.sync_error">
                ⚠ {{ m.sync_error }}
              </p>
            </td>
            <td class="px-5 py-3.5">
              <span
                class="badge"
                :class="m.status === 'active'
                  ? 'bg-green-50 text-green-700 dark:bg-green-600/10 dark:text-green-400'
                  : m.status === 'suspended'
                    ? 'bg-red-50 text-red-700 dark:bg-red-600/10 dark:text-red-400'
                    : 'bg-amber-50 text-amber-700 dark:bg-amber-600/10 dark:text-amber-400'"
              >
                {{ m.status === "active" ? "Active" : m.status === "suspended" ? "Suspendue" : "En attente" }}
              </span>
            </td>
            <td class="px-5 py-3.5">
              <span v-if="m.stalwart_synced" class="font-medium text-green-600" title="Synchronisé avec Stalwart">✓</span>
              <span v-else class="text-gray-400">…</span>
            </td>
            <td class="px-5 py-3.5">
              <div class="flex items-center justify-end gap-1">
                <button
                  v-if="!m.stalwart_synced"
                  class="rounded-lg p-2 text-gray-400 transition hover:bg-brand-50 hover:text-brand-600 dark:hover:bg-brand-600/10"
                  title="Resynchroniser avec Stalwart"
                  :disabled="resync.isPending.value"
                  @click="resync.mutate(m.id)"
                >
                  <RefreshCw class="h-4 w-4" :class="resync.isPending.value ? 'animate-spin' : ''" />
                </button>
                <button
                  v-if="m.status === 'active'"
                  class="rounded-lg p-2 text-gray-400 transition hover:bg-amber-50 hover:text-amber-600 dark:hover:bg-amber-600/10"
                  title="Suspendre la boîte"
                  @click="action.mutate({ id: m.id, op: 'suspend' })"
                >
                  <Pause class="h-4 w-4" />
                </button>
                <button
                  v-else-if="m.status === 'suspended'"
                  class="rounded-lg p-2 text-gray-400 transition hover:bg-green-50 hover:text-green-600 dark:hover:bg-green-600/10"
                  title="Réactiver la boîte"
                  @click="action.mutate({ id: m.id, op: 'activate' })"
                >
                  <Play class="h-4 w-4" />
                </button>
                <button
                  class="rounded-lg p-2 text-gray-400 transition hover:bg-brand-50 hover:text-brand-600 dark:hover:bg-brand-600/10"
                  title="Réinitialiser le mot de passe"
                  @click="resetPassword.mutate(m.id)"
                >
                  <KeyRound class="h-4 w-4" />
                </button>
                <button
                  class="rounded-lg p-2 text-gray-400 transition hover:bg-red-50 hover:text-red-600 dark:hover:bg-red-600/10"
                  title="Supprimer la boîte"
                  @click="confirmDelete(m.address, m.id)"
                >
                  <Trash2 class="h-4 w-4" />
                </button>
              </div>
            </td>
          </tr>
        </tbody>
      </table>
      <p v-if="!(mailboxes ?? []).length" class="px-5 py-8 text-center text-sm text-gray-400">
        Aucune boîte mail — créez-en une ci-dessus.
      </p>
    </div>
  </div>
</template>
