<script setup lang="ts">
import { ref } from "vue";
import { useRouter } from "vue-router";

import { apiErrorMessage } from "@/api/client";
import LandingPitchSection from "@/components/LandingPitchSection.vue";
import PetsBackground from "@/components/PetsBackground.vue";
import RolesMarquee from "@/components/RolesMarquee.vue";
import ThemeToggle from "@/components/ThemeToggle.vue";
import { useAuthStore } from "@/stores/auth";

const auth = useAuthStore();
const router = useRouter();

const email = ref("");
const password = ref("");
const loading = ref(false);
const error = ref("");

const nav = [
  { href: "#about", label: "О платформе" },
  { href: "#roles", label: "Направления" },
  { href: "#how", label: "Как работает" },
  { href: "#faq", label: "FAQ" },
];

async function submit() {
  error.value = "";
  loading.value = true;
  try {
    await auth.login(email.value, password.value);
    router.push({ name: "home" });
  } catch (e) {
    error.value = apiErrorMessage(e, "Не удалось войти");
  } finally {
    loading.value = false;
  }
}

const sections = [
  {
    icon: "🚀",
    title: "Практикуйся в реальных командах",
    text: "PrettyPet — площадка, где собираются команды от 2 до 10 человек для pet-проектов. Базовые проекты предлагает платформа, кастомные — придумываете вы.",
  },
  {
    icon: "🧩",
    title: "Находи свою роль",
    text: "Frontend, backend, дизайн, аналитика, QA, DevOps и ещё десятки направлений — выбирай свободный слот и откликайся с сопроводительным письмом.",
  },
  {
    icon: "🏆",
    title: "Расти и получай награды",
    text: "Звёзды, достижения за активность и заполненный профиль. Тёплое сообщество, где приятно учиться и создавать вместе.",
  },
];
</script>

<template>
  <div id="top" class="relative min-h-screen overflow-x-hidden scroll-smooth">
    <PetsBackground />

    <header class="relative z-10 mx-auto flex max-w-6xl items-center justify-between gap-4 px-6 py-5">
      <span class="flex shrink-0 items-center gap-2 text-2xl font-extrabold">
        <span class="text-3xl">🐾</span> PrettyPet
      </span>

      <nav class="hidden items-center gap-1 md:flex">
        <a
          v-for="item in nav"
          :key="item.href"
          :href="item.href"
          class="rounded-full px-3 py-1.5 text-sm font-semibold text-muted transition-colors hover:bg-peach-100/70 hover:text-ink dark:hover:bg-white/5"
        >
          {{ item.label }}
        </a>
      </nav>

      <div class="flex items-center gap-2">
        <router-link to="/register" class="btn-soft hidden !py-1.5 sm:inline-flex">
          Регистрация
        </router-link>
        <ThemeToggle />
      </div>
    </header>

    <!-- Hero -->
    <section class="relative z-10 mx-auto grid max-w-6xl items-center gap-10 px-6 py-10 md:grid-cols-2 md:py-20">
      <div class="space-y-6">
        <span class="chip">Платформа для IT-практики</span>
        <h1 class="text-4xl font-extrabold leading-tight md:text-5xl">
          Создавай pet-проекты <span class="text-peach-500">в команде</span> и
          прокачивайся
        </h1>
        <p class="max-w-md text-lg text-muted">
          Тёплое пространство для практики в IT. Присоединяйся к проектам или
          запускай свой — всё начинается с одного входа.
        </p>
        <div class="flex flex-wrap gap-3">
          <a href="#roles" class="btn-soft">Смотреть направления</a>
          <router-link to="/register" class="btn-primary">Начать бесплатно</router-link>
        </div>
        <div class="flex flex-wrap gap-4 pt-2 text-sm text-muted">
          <span>✓ 3 звезды при регистрации</span>
          <span>✓ Команды 2–10 человек</span>
          <span>✓ Чат с автором проекта</span>
        </div>
      </div>

      <div class="card mx-auto w-full max-w-md p-7">
        <h2 class="mb-1 text-2xl font-extrabold">С возвращением!</h2>
        <p class="mb-5 text-sm text-muted">Войдите, чтобы продолжить</p>
        <form class="space-y-4" @submit.prevent="submit">
          <div>
            <label class="label">Почта</label>
            <input v-model="email" type="email" required class="input" placeholder="you@example.com" />
          </div>
          <div>
            <label class="label">Пароль</label>
            <input v-model="password" type="password" required class="input" placeholder="••••••••" />
          </div>
          <p v-if="error" class="text-sm font-semibold text-rose-500">{{ error }}</p>
          <button class="btn-primary w-full" :disabled="loading">
            {{ loading ? "Входим..." : "Войти" }}
          </button>
        </form>
        <p class="mt-5 text-center text-sm text-muted">
          Нет аккаунта?
          <router-link to="/register" class="font-bold text-peach-600">
            Создать профиль
          </router-link>
        </p>
      </div>
    </section>

    <!-- About -->
    <section id="about" class="relative z-10 mx-auto max-w-6xl space-y-6 px-6 py-16">
      <div class="text-center">
        <span class="chip mb-4">О платформе</span>
        <h2 class="text-3xl font-extrabold">Почему PrettyPet</h2>
        <p class="mx-auto mt-3 max-w-2xl text-muted">
          Мы соединяем людей, которым не хватает командной практики, с проектами,
          где можно безопасно ошибаться и расти.
        </p>
      </div>
      <div class="grid gap-6 md:grid-cols-3">
        <div v-for="s in sections" :key="s.title" class="card p-7 transition-transform duration-300 hover:-translate-y-1">
          <div class="mb-3 text-4xl">{{ s.icon }}</div>
          <h3 class="mb-2 text-xl font-extrabold">{{ s.title }}</h3>
          <p class="text-muted">{{ s.text }}</p>
        </div>
      </div>
    </section>

    <!-- IT directions marquee -->
    <RolesMarquee />

    <!-- Selling / how-it-works / FAQ / CTA -->
    <LandingPitchSection />

    <footer class="relative z-10 mx-auto max-w-6xl border-t border-black/5 px-6 py-10 text-center text-sm text-muted dark:border-white/5">
      <nav class="mb-4 flex flex-wrap justify-center gap-4 md:hidden">
        <a v-for="item in nav" :key="item.href" :href="item.href" class="font-semibold text-peach-600">
          {{ item.label }}
        </a>
      </nav>
      <p>Сделано с теплом 🐾 · PrettyPet</p>
    </footer>
  </div>
</template>
