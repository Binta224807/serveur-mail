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
  <div class="flex min-h-screen items-center justify-center overflow-hidden bg-gray-950 px-4">
    <!-- Halos animés en arrière-plan -->
    <div class="pointer-events-none absolute inset-0 overflow-hidden">
      <div
        class="animate-drift absolute -top-48 left-1/3 h-[28rem] w-[28rem] rounded-full bg-brand-600/25 blur-[100px]"
      />
      <div
        class="animate-drift absolute -bottom-40 right-1/4 h-96 w-96 rounded-full bg-violet-600/15 blur-[100px]"
        style="animation-delay: -6s"
      />
      <div
        class="absolute inset-0 bg-[radial-gradient(ellipse_at_center,transparent_0%,rgb(3_7_18/0.6)_100%)]"
      />
    </div>

    <div class="animate-scale-in relative w-full max-w-sm">
      <div class="mb-8 flex flex-col items-center gap-3">
        <div
          class="flex h-14 w-14 items-center justify-center rounded-2xl bg-gradient-to-br from-brand-400 to-brand-600 shadow-xl shadow-brand-600/40 ring-1 ring-white/20"
        >
          <Mail class="h-7 w-7 text-white" />
        </div>
        <h1 class="text-2xl font-semibold tracking-tight text-white">Plateforme Mail</h1>
        <p class="text-sm text-gray-400">Plateforme d'hébergement de messagerie</p>
      </div>

      <form
        class="space-y-5 rounded-3xl border border-white/10 bg-white/[0.04] p-8 shadow-2xl shadow-black/40 backdrop-blur-xl"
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
            class="input w-full !rounded-xl !border-white/10 !bg-white/[0.06] !text-gray-100 focus:!border-brand-400"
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
            class="input w-full !rounded-xl !border-white/10 !bg-white/[0.06] !text-gray-100 focus:!border-brand-400"
          />
        </div>

        <Transition name="fade">
          <p v-if="error" class="rounded-xl bg-red-500/10 px-3 py-2 text-sm text-red-400 ring-1 ring-red-500/20">
            {{ error }}
          </p>
        </Transition>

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
