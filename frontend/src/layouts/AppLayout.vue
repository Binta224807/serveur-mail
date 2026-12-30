<script setup lang="ts">
import { AtSign, Globe, LayoutDashboard, LogOut, Mail, MailOpen, Menu, Moon, Settings, Sun, Users, X } from "@lucide/vue";
import { computed, ref } from "vue";
import { useRouter } from "vue-router";

import { useTheme } from "@/composables/useTheme";
import { useAuthStore } from "@/stores/auth";
import { roleLabel } from "@/utils/labels";

const auth = useAuthStore();
const router = useRouter();
const { isDark, toggle } = useTheme();
const drawerOpen = ref(false);

const links = [
  { to: "/admin/dashboard", label: "Tableau de bord", icon: LayoutDashboard, staff: true },
  { to: "/admin/domains", label: "Domaines", icon: Globe, staff: true },
  { to: "/admin/mailboxes", label: "Boîtes mail", icon: Mail, staff: true },
  { to: "/admin/aliases", label: "Alias", icon: AtSign, staff: true },
  { to: "/admin/users", label: "Utilisateurs", icon: Users, admin: true },
  { to: "/webmail", label: "Webmail", icon: MailOpen },
  { to: "/admin/settings", label: "Paramètres", icon: Settings },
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
    <!-- Bouton hamburger (mobile) -->
    <button
      class="fixed left-4 top-4 z-40 flex h-11 w-11 items-center justify-center rounded-2xl border border-white/70 bg-white/80 text-slate-600 shadow-soft backdrop-blur-xl transition hover:text-brand-600 lg:hidden dark:border-white/10 dark:bg-gray-900/80 dark:text-gray-300"
      aria-label="Menu"
      @click="drawerOpen = true"
    >
      <Menu class="h-5 w-5" />
    </button>

    <!-- Voile (mobile) -->
    <Transition name="fade">
      <div
        v-if="drawerOpen"
        class="fixed inset-0 z-40 bg-brand-950/30 backdrop-blur-sm lg:hidden"
        @click="drawerOpen = false"
      />
    </Transition>

    <!-- Sidebar : verre clair -->
    <aside
      class="fixed inset-y-0 left-0 z-50 flex w-72 flex-col border-r border-white/60 bg-white/70 backdrop-blur-2xl backdrop-saturate-150 transition-transform duration-300 ease-[cubic-bezier(0.16,1,0.3,1)] lg:static lg:translate-x-0 dark:border-white/[0.07] dark:bg-gray-950/70"
      :class="drawerOpen ? 'translate-x-0' : '-translate-x-full'"
    >
      <div class="flex items-center justify-between px-6 py-6">
        <div class="flex items-center gap-3">
          <div
            class="flex h-11 w-11 items-center justify-center rounded-2xl bg-gradient-to-br from-brand-400 to-brand-600 shadow-glow ring-1 ring-white/40"
          >
            <Mail class="h-5 w-5 text-white" />
          </div>
          <div>
            <span class="block text-base font-bold tracking-tight text-slate-900 dark:text-white">Plateforme Mail</span>
            <span class="block text-[11px] font-medium uppercase tracking-widest text-brand-500">Administration</span>
          </div>
        </div>
        <button
          class="rounded-xl p-2 text-slate-400 transition hover:bg-slate-100 lg:hidden dark:hover:bg-gray-800"
          @click="drawerOpen = false"
        >
          <X class="h-5 w-5" />
        </button>
      </div>

      <nav class="stagger flex-1 space-y-1.5 px-4 pt-2">
        <RouterLink
          v-for="link in visibleLinks"
          :key="link.to"
          :to="link.to"
          class="group flex items-center gap-3 rounded-2xl px-4 py-3 text-sm font-semibold text-slate-500 transition-all duration-200 hover:translate-x-1 hover:bg-white/80 hover:text-brand-600 hover:shadow-soft dark:text-gray-400 dark:hover:bg-white/[0.06] dark:hover:text-white"
          active-class="!translate-x-0 bg-gradient-to-r !from-brand-500 !to-brand-600 !text-white shadow-glow dark:hover:!text-white"
          @click="drawerOpen = false"
        >
          <component
            :is="link.icon"
            class="h-[18px] w-[18px] opacity-70 transition-all duration-200 group-hover:scale-110 group-hover:opacity-100"
          />
          {{ link.label }}
        </RouterLink>
      </nav>

      <div class="p-4">
        <div class="rounded-2xl border border-white/60 bg-white/60 p-3 shadow-soft backdrop-blur-xl dark:border-white/10 dark:bg-white/[0.04]">
          <div class="mb-2 flex items-center gap-3 px-1 pt-1">
            <div
              class="flex h-9 w-9 shrink-0 items-center justify-center rounded-xl bg-gradient-to-br from-brand-400 to-brand-600 text-sm font-bold text-white shadow-glow"
            >
              {{ (auth.user?.email ?? "?")[0].toUpperCase() }}
            </div>
            <div class="min-w-0">
              <p class="truncate text-xs font-semibold text-slate-700 dark:text-gray-200">{{ auth.user?.email }}</p>
              <p class="text-[11px] font-medium text-brand-500">{{ roleLabel(auth.user?.role) }}</p>
            </div>
          </div>
          <button
            class="flex w-full items-center gap-3 rounded-xl px-3 py-2 text-sm font-medium text-slate-500 transition-all duration-200 hover:bg-white/80 hover:text-slate-700 active:scale-[0.98] dark:text-gray-400 dark:hover:bg-white/[0.06] dark:hover:text-gray-200"
            :title="isDark ? 'Mode clair' : 'Mode sombre'"
            @click="toggle"
          >
            <Sun v-if="isDark" class="h-4 w-4 opacity-70" />
            <Moon v-else class="h-4 w-4 opacity-70" />
            {{ isDark ? "Mode clair" : "Mode sombre" }}
          </button>
          <button
            class="flex w-full items-center gap-3 rounded-xl px-3 py-2 text-sm font-medium text-slate-500 transition-all duration-200 hover:bg-red-50 hover:text-red-600 active:scale-[0.98] dark:text-gray-400 dark:hover:bg-red-500/10 dark:hover:text-red-400"
            @click="logout"
          >
            <LogOut class="h-4 w-4 opacity-70" /> Déconnexion
          </button>
        </div>
      </div>
    </aside>

    <main class="min-w-0 flex-1 overflow-y-auto">
      <div class="mx-auto max-w-7xl p-4 pt-20 sm:p-8 lg:pt-8">
        <router-view v-slot="{ Component }">
          <transition name="fade" mode="out-in">
            <component :is="Component" />
          </transition>
        </router-view>
      </div>
    </main>
  </div>
</template>
