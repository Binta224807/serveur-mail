<script setup lang="ts">
import { Check, KeyRound, Moon, Sun, User } from "@lucide/vue";
import { ref } from "vue";

import { useTheme } from "@/composables/useTheme";
import api, { apiError } from "@/services/api";
import { useAuthStore } from "@/stores/auth";
import { roleLabel } from "@/utils/labels";

const auth = useAuthStore();
const { isDark, setDark } = useTheme();

const currentPassword = ref("");
const newPassword = ref("");
const confirmPassword = ref("");
const pwdMessage = ref("");
const pwdError = ref("");
const pwdLoading = ref(false);

async function changePassword() {
  pwdMessage.value = "";
  pwdError.value = "";
  if (newPassword.value !== confirmPassword.value) {
    pwdError.value = "Les deux mots de passe ne correspondent pas.";
    return;
  }
  pwdLoading.value = true;
  try {
    await api.post("/auth/password/", {
      current_password: currentPassword.value,
      new_password: newPassword.value,
    });
    pwdMessage.value = "Mot de passe modifié avec succès.";
    currentPassword.value = "";
    newPassword.value = "";
    confirmPassword.value = "";
  } catch (e) {
    pwdError.value = apiError(e, "Échec du changement de mot de passe.");
  } finally {
    pwdLoading.value = false;
  }
}
</script>

<template>
  <div class="max-w-2xl space-y-6">
    <div>
      <h1 class="text-2xl font-semibold tracking-tight">Paramètres</h1>
      <p class="mt-1 text-sm text-gray-500">Votre compte et vos préférences</p>
    </div>

    <!-- Profil -->
    <div class="card animate-fade-up p-6">
      <div class="flex items-center gap-4">
        <div
          class="flex h-14 w-14 shrink-0 items-center justify-center rounded-2xl bg-gradient-to-br from-brand-500 to-brand-700 text-xl font-semibold text-white shadow-lg shadow-brand-600/30"
        >
          {{ (auth.user?.email ?? "?")[0].toUpperCase() }}
        </div>
        <div class="min-w-0">
          <p class="truncate text-lg font-semibold">{{ auth.user?.email }}</p>
          <p class="text-sm text-gray-500">{{ auth.user?.username }}</p>
          <span class="badge mt-1.5 bg-brand-50 text-brand-700 dark:bg-brand-600/10 dark:text-brand-400">
            <User class="h-3 w-3" /> {{ roleLabel(auth.user?.role) }}
          </span>
        </div>
      </div>
    </div>

    <!-- Apparence -->
    <div class="card animate-fade-up p-6" style="animation-delay: 60ms">
      <h2 class="mb-1 font-semibold">Apparence</h2>
      <p class="mb-4 text-sm text-gray-500">Thème de l'interface</p>
      <div class="flex gap-2">
        <button
          class="btn-secondary flex-1 gap-2 py-3"
          :class="!isDark ? '!border-brand-500 !bg-brand-50 !text-brand-700 ring-2 ring-brand-500/20 dark:!bg-brand-600/10 dark:!text-brand-400' : ''"
          @click="setDark(false)"
        >
          <Sun class="h-4 w-4" /> Clair
          <Check v-if="!isDark" class="ml-auto h-4 w-4" />
        </button>
        <button
          class="btn-secondary flex-1 gap-2 py-3"
          :class="isDark ? '!border-brand-500 !bg-brand-50 !text-brand-700 ring-2 ring-brand-500/20 dark:!bg-brand-600/10 dark:!text-brand-400' : ''"
          @click="setDark(true)"
        >
          <Moon class="h-4 w-4" /> Sombre
          <Check v-if="isDark" class="ml-auto h-4 w-4" />
        </button>
      </div>
    </div>

    <!-- Sécurité -->
    <div class="card animate-fade-up p-6" style="animation-delay: 120ms">
      <h2 class="mb-1 flex items-center gap-2 font-semibold">
        <KeyRound class="h-4 w-4 text-gray-400" /> Sécurité
      </h2>
      <p class="mb-4 text-sm text-gray-500">Changer le mot de passe de votre compte plateforme</p>
      <form class="space-y-3" @submit.prevent="changePassword">
        <input
          v-model="currentPassword"
          type="password"
          required
          autocomplete="current-password"
          placeholder="Mot de passe actuel"
          class="input w-full"
        />
        <input
          v-model="newPassword"
          type="password"
          required
          minlength="12"
          autocomplete="new-password"
          placeholder="Nouveau mot de passe (12 caractères min.)"
          class="input w-full"
        />
        <input
          v-model="confirmPassword"
          type="password"
          required
          autocomplete="new-password"
          placeholder="Confirmer le nouveau mot de passe"
          class="input w-full"
        />
        <p v-if="pwdError" class="rounded-xl bg-red-50 px-3 py-2 text-sm text-red-600 dark:bg-red-500/10 dark:text-red-400">
          {{ pwdError }}
        </p>
        <p v-if="pwdMessage" class="rounded-xl bg-green-50 px-3 py-2 text-sm text-green-600 dark:bg-green-500/10 dark:text-green-400">
          {{ pwdMessage }}
        </p>
        <button type="submit" class="btn-primary" :disabled="pwdLoading">
          {{ pwdLoading ? "Modification…" : "Changer le mot de passe" }}
        </button>
      </form>
    </div>
  </div>
</template>
