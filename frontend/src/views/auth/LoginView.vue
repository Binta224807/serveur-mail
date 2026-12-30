<script setup lang="ts">
import { Mail } from "@lucide/vue";
import { ref } from "vue";
import { useRouter } from "vue-router";

import { useAuthStore } from "@/stores/auth";
import { useMailStore } from "@/stores/mail";

const auth = useAuthStore();
const mail = useMailStore();
const router = useRouter();
const email = ref("");
const password = ref("");
const error = ref("");
const loading = ref(false);

async function submit() {
  loading.value = true;
  error.value = "";
  try {
    // 1) Compte plateforme (admin / gestionnaire) → espace d'administration
    await auth.login(email.value, password.value);
    router.push({ name: "dashboard" });
    return;
  } catch {
    /* pas un compte plateforme — on tente une boîte mail */
  }
  try {
    // 2) Compte de boîte mail (alice@example.test…) → webmail directement
    await mail.login(email.value, password.value);
    router.push({ name: "webmail" });
    return;
  } catch {
    /* ni l'un ni l'autre */
  }
  mail.error = "";
  error.value = "Identifiants invalides.";
  loading.value = false;
}
</script>

<template>
  <div class="flex min-h-screen items-center justify-center overflow-hidden bg-surface-50 px-4">
    <!-- Halos bleus animés -->
    <div class="pointer-events-none absolute inset-0 overflow-hidden">
      <div
        class="animate-drift absolute -top-48 left-1/4 h-[30rem] w-[30rem] rounded-full bg-brand-400/25 blur-[110px]"
      />
      <div
        class="animate-drift absolute -bottom-40 right-1/4 h-96 w-96 rounded-full bg-violet-400/15 blur-[110px]"
        style="animation-delay: -6s"
      />
      <div
        class="animate-drift absolute left-1/2 top-1/2 h-72 w-72 -translate-x-1/2 -translate-y-1/2 rounded-full bg-brand-300/20 blur-[90px]"
        style="animation-delay: -10s"
      />
      <!-- Grille décorative subtile -->
      <div
        class="absolute inset-0 opacity-[0.35] [background-image:linear-gradient(rgb(59_130_246/0.05)_1px,transparent_1px),linear-gradient(90deg,rgb(59_130_246/0.05)_1px,transparent_1px)] [background-size:44px_44px]"
      />
    </div>

    <div class="animate-scale-in relative w-full max-w-md">
      <div class="mb-10 flex flex-col items-center gap-4">
        <div
          class="flex h-16 w-16 items-center justify-center rounded-3xl bg-gradient-to-br from-brand-400 to-brand-600 shadow-glow ring-4 ring-white/50"
        >
          <Mail class="h-8 w-8 text-white" />
        </div>
        <div class="text-center">
          <h1 class="text-3xl font-bold tracking-tight text-slate-900">Plateforme Mail</h1>
          <p class="mt-1 text-sm font-medium text-slate-500">Hébergement de messagerie professionnel</p>
        </div>
      </div>

      <form
        class="space-y-5 rounded-[2rem] border border-white/80 bg-white/70 p-8 shadow-lift backdrop-blur-2xl backdrop-saturate-150"
        @submit.prevent="submit"
      >
        <div class="space-y-1.5">
          <label class="text-sm font-semibold text-slate-600" for="email">E-mail</label>
          <input
            id="email"
            v-model="email"
            type="email"
            required
            autocomplete="username"
            placeholder="admin@platform.local"
            class="input w-full !rounded-2xl py-3"
          />
        </div>

        <div class="space-y-1.5">
          <label class="text-sm font-semibold text-slate-600" for="password">Mot de passe</label>
          <input
            id="password"
            v-model="password"
            type="password"
            required
            autocomplete="current-password"
            placeholder="••••••••••••"
            class="input w-full !rounded-2xl py-3"
          />
        </div>

        <Transition name="fade">
          <p v-if="error" class="rounded-2xl bg-red-50 px-4 py-3 text-sm font-medium text-red-600 ring-1 ring-red-100">
            {{ error }}
          </p>
        </Transition>

        <button
          type="submit"
          :disabled="loading"
          class="btn-primary w-full justify-center py-3 text-base"
        >
          {{ loading ? "Connexion…" : "Se connecter" }}
        </button>

        <p class="pt-1 text-center text-sm text-slate-500">
          Comptes plateforme et boîtes mail acceptés — chacun arrive sur son espace.
        </p>

        <p class="text-center text-sm text-slate-500">
          Pas encore de compte ?
          <RouterLink :to="{ name: 'register' }" class="font-semibold text-brand-600 hover:underline">
            Créer un compte
          </RouterLink>
        </p>
      </form>

      <p class="mt-8 text-center text-xs font-medium text-slate-400">
        Plateforme de messagerie auto-hébergée · Stalwart + Django + Vue
      </p>
    </div>
  </div>
</template>
