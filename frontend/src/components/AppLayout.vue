<script setup lang="ts">
import { ref } from "vue";
import { useRouter } from "vue-router";

import NotificationBell from "@/components/NotificationBell.vue";
import ThemeToggle from "@/components/ThemeToggle.vue";
import { useAuthStore } from "@/stores/auth";

const auth = useAuthStore();
const router = useRouter();
const sidebarOpen = ref(false);

const nav = [
  { name: "home", label: "Главная", icon: "🏠" },
  { name: "my-projects", label: "Мои проекты", icon: "📁" },
  { name: "profile", label: "Профиль", icon: "👤" },
  { name: "news", label: "Новости", icon: "📰" },
  { name: "chat", label: "Сообщения", icon: "💬" },
  { name: "settings", label: "Настройки", icon: "⚙️" },
];

function navigate(name: string) {
  router.push({ name });
  sidebarOpen.value = false;
}

function logout() {
  auth.logout();
  router.push({ name: "landing" });
}
</script>

<template>
  <div class="min-h-screen">
    <!-- Top bar -->
    <header
      class="sticky top-0 z-30 flex items-center justify-between gap-3 border-b border-black/5 bg-cream/80 px-4 py-3 backdrop-blur-md dark:border-white/5"
    >
      <div class="flex items-center gap-3">
        <button class="btn-ghost h-10 w-10 !px-0" @click="sidebarOpen = !sidebarOpen">
          ☰
        </button>
        <router-link to="/app" class="flex items-center gap-2 font-extrabold">
          <span class="text-2xl">🐾</span>
          <span class="text-xl">PrettyPet</span>
        </router-link>
      </div>
      <div class="flex items-center gap-2">
        <router-link
          to="/app/profile"
          class="chip"
          title="Баланс звёзд"
        >
          ⭐ {{ auth.user?.balance_stars ?? 0 }}
        </router-link>
        <NotificationBell />
        <ThemeToggle />
      </div>
    </header>

    <!-- Sidebar -->
    <transition name="fade">
      <div
        v-if="sidebarOpen"
        class="fixed inset-0 z-40 bg-black/30 backdrop-blur-sm"
        @click="sidebarOpen = false"
      />
    </transition>
    <aside
      class="fixed left-0 top-0 z-50 flex h-full w-72 flex-col gap-2 bg-surface p-5 shadow-soft transition-transform duration-300 ease-smooth"
      :class="sidebarOpen ? 'translate-x-0' : '-translate-x-full'"
    >
      <div class="mb-4 flex items-center justify-between">
        <span class="flex items-center gap-2 text-xl font-extrabold">
          <span class="text-2xl">🐾</span> PrettyPet
        </span>
        <button class="btn-ghost h-9 w-9 !px-0" @click="sidebarOpen = false">✕</button>
      </div>

      <button
        v-for="item in nav"
        :key="item.name"
        class="flex items-center gap-3 rounded-2xl px-4 py-3 text-left font-semibold hover:bg-peach-100/70 dark:hover:bg-white/5"
        @click="navigate(item.name)"
      >
        <span class="text-xl">{{ item.icon }}</span>
        {{ item.label }}
      </button>

      <button
        v-if="auth.isAdmin"
        class="flex items-center gap-3 rounded-2xl px-4 py-3 text-left font-semibold hover:bg-peach-100/70 dark:hover:bg-white/5"
        @click="navigate('admin')"
      >
        <span class="text-xl">🛡️</span> Админка
      </button>

      <div class="my-3 border-t border-black/5 dark:border-white/5" />

      <button class="btn-primary w-full" @click="navigate('create-project')">
        ✨ Создать проект
      </button>

      <button class="btn-ghost mt-auto w-full justify-start" @click="logout">
        🚪 Выйти
      </button>
    </aside>

    <main class="relative z-10 mx-auto w-full max-w-6xl px-4 py-6">
      <router-view v-slot="{ Component }">
        <transition name="fade" mode="out-in">
          <component :is="Component" />
        </transition>
      </router-view>
    </main>
  </div>
</template>
