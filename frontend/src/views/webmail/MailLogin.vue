<script setup lang="ts">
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
  <div class="mx-auto max-w-sm space-y-5 rounded-2xl border border-gray-200 bg-white p-8 dark:border-gray-800 dark:bg-gray-900">
    <h2 class="text-lg font-semibold">Connexion à la boîte mail</h2>
    <p class="text-sm text-gray-500">
      Identifiants du compte de messagerie (ex. alice@example.test).
    </p>
    <form class="space-y-4" @submit.prevent="submit">
      <input
        v-model="address"
        type="email"
        required
        placeholder="alice@example.test"
        class="w-full rounded-lg border border-gray-300 bg-transparent px-3 py-2 text-sm dark:border-gray-700"
      />
      <input
        v-model="password"
        type="password"
        required
        placeholder="Mot de passe"
        class="w-full rounded-lg border border-gray-300 bg-transparent px-3 py-2 text-sm dark:border-gray-700"
      />
      <p v-if="mail.error" class="text-sm text-red-600">{{ mail.error }}</p>
      <button
        type="submit"
        :disabled="loading"
        class="w-full rounded-lg bg-brand-600 py-2 text-sm font-medium text-white disabled:opacity-50"
      >
        {{ loading ? "Connexion…" : "Ouvrir la boîte" }}
      </button>
    </form>
  </div>
</template>
