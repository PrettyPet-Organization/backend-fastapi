import { createRouter, createWebHistory } from "vue-router";

import { tokenStore } from "@/api/client";
import { useAuthStore } from "@/stores/auth";

const router = createRouter({
  history: createWebHistory(),
  scrollBehavior: () => ({ top: 0 }),
  routes: [
    {
      path: "/",
      name: "landing",
      component: () => import("@/pages/LandingPage.vue"),
      meta: { guestOnly: true },
    },
    {
      path: "/register",
      name: "register",
      component: () => import("@/pages/RegisterPage.vue"),
      meta: { guestOnly: true },
    },
    {
      path: "/app",
      component: () => import("@/components/AppLayout.vue"),
      meta: { requiresAuth: true },
      children: [
        {
          path: "",
          name: "home",
          component: () => import("@/pages/HomePage.vue"),
        },
        {
          path: "projects/:id",
          name: "project",
          component: () => import("@/pages/ProjectPage.vue"),
        },
        {
          path: "my",
          name: "my-projects",
          component: () => import("@/pages/MyProjectsPage.vue"),
        },
        {
          path: "create",
          name: "create-project",
          component: () => import("@/pages/CreateProjectPage.vue"),
        },
        {
          path: "profile",
          name: "profile",
          component: () => import("@/pages/ProfilePage.vue"),
        },
        {
          path: "news",
          name: "news",
          component: () => import("@/pages/NewsPage.vue"),
        },
        {
          path: "settings",
          name: "settings",
          component: () => import("@/pages/SettingsPage.vue"),
        },
        {
          path: "chat/:id?",
          name: "chat",
          component: () => import("@/pages/ChatPage.vue"),
        },
        {
          path: "admin",
          name: "admin",
          component: () => import("@/pages/AdminPage.vue"),
          meta: { requiresAdmin: true },
        },
      ],
    },
    { path: "/:pathMatch(.*)*", redirect: "/" },
  ],
});

router.beforeEach(async (to) => {
  const auth = useAuthStore();
  const loggedIn = !!tokenStore.access;

  if (loggedIn && !auth.user) {
    await auth.fetchUser();
  }

  if (to.meta.requiresAuth && !auth.isAuthenticated) {
    return { name: "landing" };
  }
  if (to.meta.guestOnly && auth.isAuthenticated) {
    return { name: "home" };
  }
  if (to.meta.requiresAdmin && !auth.isAdmin) {
    return { name: "home" };
  }
  return true;
});

export default router;
