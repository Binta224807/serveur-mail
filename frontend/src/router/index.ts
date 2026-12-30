import { createRouter, createWebHistory } from "vue-router";

import { useAuthStore } from "@/stores/auth";

const router = createRouter({
  history: createWebHistory(),
  routes: [
    {
      path: "/",
      name: "home",
      component: () => import("@/views/HomeView.vue"),
      meta: { public: true },
    },
    {
      path: "/login",
      name: "login",
      component: () => import("@/views/auth/LoginView.vue"),
      meta: { public: true },
    },
    {
      path: "/register",
      name: "register",
      component: () => import("@/views/auth/RegisterView.vue"),
      meta: { public: true },
    },
    {
      path: "/webmail",
      name: "webmail",
      component: () => import("@/views/webmail/WebmailView.vue"),
      meta: { public: true },
    },
    {
      // Espace d'administration : préfixe /admin, accès réservé au staff.
      path: "/admin",
      component: () => import("@/layouts/AppLayout.vue"),
      children: [
        { path: "", redirect: { name: "dashboard" } },
        {
          path: "dashboard",
          name: "dashboard",
          component: () => import("@/views/dashboard/DashboardView.vue"),
          meta: { staff: true },
        },
        {
          path: "domains",
          name: "domains",
          component: () => import("@/views/domains/DomainsView.vue"),
          meta: { staff: true },
        },
        {
          path: "mailboxes",
          name: "mailboxes",
          component: () => import("@/views/mailboxes/MailboxesView.vue"),
          meta: { staff: true },
        },
        {
          path: "aliases",
          name: "aliases",
          component: () => import("@/views/mailboxes/AliasesView.vue"),
          meta: { staff: true },
        },
        {
          path: "users",
          name: "users",
          component: () => import("@/views/administration/UsersView.vue"),
          meta: { admin: true },
        },
        {
          path: "settings",
          name: "settings",
          component: () => import("@/views/settings/SettingsView.vue"),
        },
      ],
    },
    // Anciennes URL admin → nouvelles (compatibilité)
    { path: "/dashboard", redirect: "/admin/dashboard" },
    { path: "/domains", redirect: "/admin/domains" },
    { path: "/mailboxes", redirect: "/admin/mailboxes" },
    { path: "/aliases", redirect: "/admin/aliases" },
    { path: "/users", redirect: "/admin/users" },
    { path: "/settings", redirect: "/admin/settings" },
    { path: "/:pathMatch(.*)*", redirect: "/" },
  ],
});

/** Page d'atterrissage adaptée au rôle : le staff va au tableau de bord,
 * un simple utilisateur va directement à son webmail. */
function homeFor(auth: ReturnType<typeof useAuthStore>) {
  return auth.isStaff ? { name: "dashboard" } : { name: "webmail" };
}

router.beforeEach((to) => {
  const auth = useAuthStore();
  if (!to.meta.public && !auth.isAuthenticated) {
    return { name: "login" };
  }
  if (to.name === "login" && auth.isAuthenticated) {
    return homeFor(auth);
  }
  if (to.meta.staff && !auth.isStaff) {
    return { name: "webmail" };
  }
  if (to.meta.admin && !auth.isAdmin) {
    return homeFor(auth);
  }
  return true;
});

// Rechargement unique si un chunk lazy échoue (cache navigateur
// obsolète après un déploiement) — évite une page blanche définitive.
router.onError((error) => {
  if (/loading chunk|dynamically imported module|Importing a module script/i.test(String(error))) {
    const key = "chunk-reload";
    if (!sessionStorage.getItem(key)) {
      sessionStorage.setItem(key, "1");
      window.location.reload();
    }
  }
});

export default router;
