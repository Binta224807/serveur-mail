<script setup lang="ts">
import { AtSign, Globe, LayoutDashboard, LogOut, Mail, MailOpen, Settings, Users } from "@lucide/vue";
import { useRouter } from "vue-router";

import { useAuthStore } from "@/stores/auth";

const auth = useAuthStore();
const router = useRouter();

const links = [
  { to: "/", label: "Tableau de bord", icon: LayoutDashboard },
  { to: "/domains", label: "Domaines", icon: Globe },
  { to: "/mailboxes", label: "Boîtes mail", icon: Mail },
  { to: "/aliases", label: "Alias", icon: AtSign },
  { to: "/users", label: "Utilisateurs", icon: Users },
  { to: "/webmail", label: "Webmail", icon: MailOpen },
  { to: "/settings", label: "Paramètres", icon: Settings },
];

function logout() {
  auth.logout();
  router.push({ name: "login" });
}
</script>

<template>
  <div class="flex min-h-screen">
    <aside class="flex w-60 flex-col border-r border-gray-200 bg-white dark:border-gray-800 dark:bg-gray-900">
      <div class="px-5 py-4 text-lg font-semibold text-brand-600">Mail Platform</div>
      <nav class="flex-1 space-y-1 px-3">
        <RouterLink
          v-for="link in links"
          :key="link.to"
          :to="link.to"
          class="flex items-center gap-3 rounded-lg px-3 py-2 text-sm font-medium text-gray-600 hover:bg-gray-100 dark:text-gray-300 dark:hover:bg-gray-800"
          active-class="!bg-brand-50 !text-brand-700 dark:!bg-gray-800"
        >
          <component :is="link.icon" class="h-4 w-4" />
          {{ link.label }}
        </RouterLink>
      </nav>
      <button
        class="m-3 flex items-center gap-3 rounded-lg px-3 py-2 text-sm text-gray-600 hover:bg-gray-100 dark:text-gray-300 dark:hover:bg-gray-800"
        @click="logout"
      >
        <LogOut class="h-4 w-4" /> Déconnexion
      </button>
    </aside>
    <main class="flex-1 overflow-y-auto p-6">
      <router-view />
    </main>
  </div>
</template>
