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
    <aside class="flex w-64 flex-col bg-gray-900 text-gray-300 dark:bg-gray-950 dark:ring-1 dark:ring-gray-800">
      <div class="flex items-center gap-2.5 px-6 py-5">
        <div class="flex h-8 w-8 items-center justify-center rounded-lg bg-brand-600">
          <Mail class="h-4 w-4 text-white" />
        </div>
        <span class="text-lg font-semibold tracking-tight text-white">Mail Platform</span>
      </div>

      <nav class="flex-1 space-y-1 px-3">
        <RouterLink
          v-for="link in visibleLinks"
          :key="link.to"
          :to="link.to"
          class="group flex items-center gap-3 rounded-lg px-3 py-2.5 text-sm font-medium transition hover:bg-white/10 hover:text-white"
          active-class="!bg-brand-600 !text-white shadow-sm"
        >
          <component :is="link.icon" class="h-4 w-4 opacity-70 transition group-hover:opacity-100" />
          {{ link.label }}
        </RouterLink>
      </nav>

      <div class="space-y-1 border-t border-white/10 p-3">
        <button
          class="flex w-full items-center gap-3 rounded-lg px-3 py-2.5 text-sm font-medium transition hover:bg-white/10 hover:text-white"
          :title="isDark ? 'Mode clair' : 'Mode sombre'"
          @click="toggle"
        >
          <Sun v-if="isDark" class="h-4 w-4 opacity-70" />
          <Moon v-else class="h-4 w-4 opacity-70" />
          {{ isDark ? "Mode clair" : "Mode sombre" }}
        </button>
        <button
          class="flex w-full items-center gap-3 rounded-lg px-3 py-2.5 text-sm font-medium text-gray-400 transition hover:bg-white/10 hover:text-white"
          @click="logout"
        >
          <LogOut class="h-4 w-4 opacity-70" /> Déconnexion
        </button>
      </div>
    </aside>

    <main class="min-w-0 flex-1 overflow-y-auto">
      <div class="mx-auto max-w-7xl p-8">
        <router-view v-slot="{ Component }">
          <transition name="fade" mode="out-in">
            <component :is="Component" />
          </transition>
        </router-view>
      </div>
    </main>
  </div>
</template>
