<script setup lang="ts">
import { useAuthStore } from "@/stores/auth";

const auth = useAuthStore();
</script>

<template>
  <div class="space-y-6">
    <h1 class="text-2xl font-semibold">Paramètres</h1>
    <div class="rounded-xl border border-gray-200 bg-white p-5 dark:border-gray-800 dark:bg-gray-900">
      <p class="text-sm text-gray-500">Compte connecté</p>
      <p class="mt-1 font-medium">{{ auth.user?.email }}</p>
      <p class="text-sm text-gray-400">Rôle : {{ auth.user?.role }}</p>
    </div>
  </div>
</template>
