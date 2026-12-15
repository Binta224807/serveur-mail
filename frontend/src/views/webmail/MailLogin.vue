<script setup lang="ts">
import { Inbox } from "@lucide/vue";
import { ref } from "vue";

import { useMailStore } from "@/stores/mail";

const mail = useMailStore();
const address = ref(mail.address || "@example.test");
const password = ref("");
const loading = ref(false);

async function submit() {
  loading.value = true;
  try {
    await mail.login(address.value, password.value);
  } catch {
    /* erreur affichée via mail.error */
  } finally {
    loading.value = false;
  }
}
</script>

<template>
  <div class="mx-auto max-w-sm space-y-5 pt-10">
    <div class="flex flex-col items-center gap-2 text-center">
      <div class="flex h-12 w-12 items-center justify-center rounded-xl bg-brand-50 text-brand-600 dark:bg-brand-600/10 dark:text-brand-400">
        <Inbox class="h-6 w-6" />
      </div>
      <h2 class="text-lg font-semibold tracking-tight">Connexion à la boîte mail</h2>
      <p class="text-sm text-gray-500">
        Identifiants du compte de messagerie (ex. alice@example.test).
      </p>
    </div>
    <form class="card space-y-4 p-6" @submit.prevent="submit">
      <input
        v-model="address"
        type="email"
        required
        placeholder="alice@example.test"
        class="input w-full"
      />
      <input
        v-model="password"
        type="password"
        required
        placeholder="Mot de passe"
        class="input w-full"
      />
      <p v-if="mail.error" class="rounded-lg bg-red-50 px-3 py-2 text-sm text-red-600 dark:bg-red-500/10 dark:text-red-400">
        {{ mail.error }}
      </p>
      <button
        type="submit"
        :disabled="loading"
        class="btn-primary w-full justify-center"
      >
        {{ loading ? "Connexion…" : "Ouvrir la boîte" }}
      </button>
    </form>
  </div>
</template>
