<script setup lang="ts">
import { AtSign, Globe, LayoutDashboard, LogOut, Mail, MailOpen, Moon, Settings, Sun, Users } from "@lucide/vue";
import { computed } from "vue";
import { useRouter } from "vue-router";

import { useTheme } from "@/composables/useTheme";
import { useAuthStore } from "@/stores/auth";
import { roleLabel } from "@/utils/labels";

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
    <aside
      class="flex w-64 flex-col border-r border-white/5 bg-gradient-to-b from-gray-950/90 via-gray-900/85 to-brand-950/70 text-gray-400 backdrop-blur-2xl"
    >
      <div class="flex items-center gap-3 px-6 py-6">
        <div
          class="flex h-9 w-9 items-center justify-center rounded-xl bg-gradient-to-br from-brand-400 to-brand-600 shadow-lg shadow-brand-600/40"
        >
          <Mail class="h-[18px] w-[18px] text-white" />
        </div>
        <div>
          <span class="block text-base font-semibold tracking-tight text-white">Plateforme Mail</span>
          <span class="block text-[11px] font-medium uppercase tracking-widest text-gray-500">Administration</span>
        </div>
      </div>

      <nav class="stagger flex-1 space-y-1 px-3 pt-2">
        <RouterLink
          v-for="link in visibleLinks"
          :key="link.to"
          :to="link.to"
          class="group flex items-center gap-3 rounded-xl px-3 py-2.5 text-sm font-medium transition-all duration-200 hover:translate-x-0.5 hover:bg-white/[0.08] hover:text-white"
          active-class="!translate-x-0 bg-gradient-to-r !from-brand-600 !to-brand-500 !text-white shadow-lg shadow-brand-600/30"
        >
          <component
            :is="link.icon"
            class="h-4 w-4 opacity-60 transition-all duration-200 group-hover:scale-110 group-hover:opacity-100"
          />
          {{ link.label }}
        </RouterLink>
      </nav>

      <div class="space-y-1 p-3">
        <div class="rounded-xl bg-white/5 p-3 ring-1 ring-white/10 backdrop-blur">
          <div class="mb-2 flex items-center gap-2.5 px-1">
            <div
              class="flex h-7 w-7 shrink-0 items-center justify-center rounded-full bg-gradient-to-br from-brand-500 to-brand-700 text-xs font-semibold text-white"
            >
              {{ (auth.user?.email ?? "?")[0].toUpperCase() }}
            </div>
            <div class="min-w-0">
              <p class="truncate text-xs font-medium text-gray-200">{{ auth.user?.email }}</p>
              <p class="text-[11px] text-gray-500">{{ roleLabel(auth.user?.role) }}</p>
            </div>
          </div>
          <button
            class="flex w-full items-center gap-3 rounded-lg px-3 py-2 text-sm font-medium transition-all duration-200 hover:bg-white/10 hover:text-white active:scale-[0.98]"
            :title="isDark ? 'Mode clair' : 'Mode sombre'"
            @click="toggle"
          >
            <Sun v-if="isDark" class="h-4 w-4 opacity-70" />
            <Moon v-else class="h-4 w-4 opacity-70" />
            {{ isDark ? "Mode clair" : "Mode sombre" }}
          </button>
          <button
            class="flex w-full items-center gap-3 rounded-lg px-3 py-2 text-sm font-medium transition-all duration-200 hover:bg-white/10 hover:text-white active:scale-[0.98]"
            @click="logout"
          >
            <LogOut class="h-4 w-4 opacity-70" /> Déconnexion
          </button>
        </div>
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
