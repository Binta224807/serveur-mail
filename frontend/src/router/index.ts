import { createRouter, createWebHistory } from "vue-router";

import { useAuthStore } from "@/stores/auth";

const router = createRouter({
  history: createWebHistory(),
  routes: [
    {
      path: "/login",
      name: "login",
      component: () => import("@/views/auth/LoginView.vue"),
      meta: { public: true },
    },
    {
      path: "/webmail",
      name: "webmail",
      component: () => import("@/views/webmail/WebmailView.vue"),
      meta: { public: true },
    },
    {
      path: "/",
      component: () => import("@/layouts/AppLayout.vue"),
      children: [
        {
          path: "",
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

export default router;
