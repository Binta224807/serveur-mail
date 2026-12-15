<script setup lang="ts">
import { Mail } from "@lucide/vue";
import { ref } from "vue";
import { useRouter } from "vue-router";

import { useAuthStore } from "@/stores/auth";

const auth = useAuthStore();
const router = useRouter();
const email = ref("");
const password = ref("");
const error = ref("");
const loading = ref(false);

async function submit() {
  loading.value = true;
  error.value = "";
  try {
    await auth.login(email.value, password.value);
    router.push({ name: "dashboard" });
  } catch {
    error.value = "Identifiants invalides.";
  } finally {
    loading.value = false;
  }
}
</script>

<template>
  <div class="flex min-h-screen items-center justify-center bg-gray-950 px-4">
    <!-- Fond décoratif -->
    <div class="pointer-events-none absolute inset-0 overflow-hidden">
      <div class="absolute -top-40 left-1/2 h-96 w-[42rem] -translate-x-1/2 rounded-full bg-brand-600/20 blur-3xl" />
    </div>

    <div class="relative w-full max-w-sm">
      <div class="mb-8 flex flex-col items-center gap-3">
        <div class="flex h-14 w-14 items-center justify-center rounded-2xl bg-brand-600 shadow-lg shadow-brand-600/30">
          <Mail class="h-7 w-7 text-white" />
        </div>
        <h1 class="text-2xl font-semibold tracking-tight text-white">Mail Platform</h1>
        <p class="text-sm text-gray-400">Plateforme d'hébergement de messagerie</p>
      </div>

      <form
        class="space-y-5 rounded-2xl border border-gray-800 bg-gray-900/80 p-8 shadow-2xl backdrop-blur"
        @submit.prevent="submit"
      >
        <div class="space-y-1.5">
          <label class="text-sm font-medium text-gray-300" for="email">E-mail</label>
          <input
            id="email"
            v-model="email"
            type="email"
            required
            autocomplete="username"
            class="input w-full !border-gray-700 !bg-gray-800/60 !text-gray-100"
          />
        </div>

        <div class="space-y-1.5">
          <label class="text-sm font-medium text-gray-300" for="password">Mot de passe</label>
          <input
            id="password"
            v-model="password"
            type="password"
            required
            autocomplete="current-password"
            class="input w-full !border-gray-700 !bg-gray-800/60 !text-gray-100"
          />
        </div>

        <p v-if="error" class="rounded-lg bg-red-500/10 px-3 py-2 text-sm text-red-400">{{ error }}</p>

        <button
          type="submit"
          :disabled="loading"
          class="btn-primary w-full justify-center py-2.5"
        >
          {{ loading ? "Connexion…" : "Se connecter" }}
        </button>
      </form>
    </div>
  </div>
</template>
