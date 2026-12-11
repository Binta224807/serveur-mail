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
      path: "/",
      component: () => import("@/layouts/AppLayout.vue"),
      children: [
        {
          path: "",
          name: "dashboard",
          component: () => import("@/views/dashboard/DashboardView.vue"),
        },
        {
          path: "domains",
          name: "domains",
          component: () => import("@/views/domains/DomainsView.vue"),
        },
        {
          path: "mailboxes",
          name: "mailboxes",
          component: () => import("@/views/mailboxes/MailboxesView.vue"),
        },
        {
          path: "aliases",
          name: "aliases",
          component: () => import("@/views/mailboxes/AliasesView.vue"),
        },
        {
          path: "users",
          name: "users",
          component: () => import("@/views/administration/UsersView.vue"),
        },
        {
          path: "webmail",
          name: "webmail",
          component: () => import("@/views/webmail/WebmailView.vue"),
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

router.beforeEach((to) => {
  const auth = useAuthStore();
  if (!to.meta.public && !auth.isAuthenticated) {
    return { name: "login" };
  }
  if (to.name === "login" && auth.isAuthenticated) {
    return { name: "dashboard" };
  }
  return true;
});

export default router;
