<script setup lang="ts">
import { AtSign, Globe, LayoutDashboard, LogOut, Mail, MailOpen, Moon, Settings, Sun, Users } from "@lucide/vue";
import { computed } from "vue";
import { useRouter } from "vue-router";

import { useTheme } from "@/composables/useTheme";
import { useAuthStore } from "@/stores/auth";

const auth = useAuthStore();
const router = useRouter();
const { isDark, toggle } = useTheme();

const links = [
  { to: "/", label: "Tableau de bord", icon: LayoutDashboard, staff: true },
  { to: "/domains", label: "Domaines", icon: Globe, staff: true },
  { to: "/mailboxes", label: "Boîtes mail", icon: Mail, staff: true },
  { to: "/aliases", label: "Alias", icon: AtSign, staff: true },
  { to: "/users", label: "Utilisateurs", icon: Users, admin: true },
  { to: "/webmail", label: "Webmail", icon: MailOpen },
  { to: "/settings", label: "Paramètres", icon: Settings },
];

const visibleLinks = computed(() =>
  links.filter(
    (l) =>
      (!l.staff || auth.isStaff) &&
      (!l.admin || auth.isAdmin),
  ),
);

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
          v-for="link in visibleLinks"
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
        class="mx-3 flex items-center gap-3 rounded-lg px-3 py-2 text-sm text-gray-600 hover:bg-gray-100 dark:text-gray-300 dark:hover:bg-gray-800"
        :title="isDark ? 'Mode clair' : 'Mode sombre'"
        @click="toggle"
      >
        <Sun v-if="isDark" class="h-4 w-4" />
        <Moon v-else class="h-4 w-4" />
        {{ isDark ? "Mode clair" : "Mode sombre" }}
      </button>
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
