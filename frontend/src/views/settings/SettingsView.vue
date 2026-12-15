<script setup lang="ts">
import { useAuthStore } from "@/stores/auth";
import { roleLabel } from "@/utils/labels";

const auth = useAuthStore();
</script>

<template>
  <div class="space-y-6">
    <h1 class="text-2xl font-semibold">Paramètres</h1>
    <div class="card p-5">
      <p class="text-sm text-gray-500">Compte connecté</p>
      <p class="mt-1 font-medium">{{ auth.user?.email }}</p>
      <p class="text-sm text-gray-400">Rôle : {{ roleLabel(auth.user?.role) }}</p>
    </div>
  </div>
</template>
