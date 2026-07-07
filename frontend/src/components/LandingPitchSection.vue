<script setup lang="ts">
const steps = [
  {
    num: "01",
    title: "Создай профиль",
    text: "Регистрация за минуту — почта и пароль. Остальное можно заполнить позже, но полный профиль повышает шанс попасть в команду.",
    icon: "👤",
  },
  {
    num: "02",
    title: "Найди проект",
    text: "Листай грядку проектов, фильтруй по роли, формату и размеру команды. Базовые — от платформы, кастомные — с идеей автора.",
    icon: "🔎",
  },
  {
    num: "03",
    title: "Откликнись",
    text: "Напиши сопроводительное, выбери роль из свободных слотов и приложи резюме. Автор увидит заявку и откроет чат.",
    icon: "💬",
  },
  {
    num: "04",
    title: "Работай в команде",
    text: "Собирайте pet-проект, прокачивайте навыки и получайте награды за активность. Или запусти свой проект и найди людей.",
    icon: "🚀",
  },
];

const benefits = [
  {
    icon: "🎯",
    title: "Практика, а не теория",
    text: "Реальные команды, дедлайны и роли — как на работе, но без давления первого оффера.",
  },
  {
    icon: "🤝",
    title: "Живое общение",
    text: "Чат с автором проекта сразу после заявки — уточняйте детали, как на собеседовании.",
  },
  {
    icon: "⭐",
    title: "Прозрачная экономика",
    text: "3 звезды при регистрации. Создание проекта — 2, участие — 1. Всё видно в профиле.",
  },
  {
    icon: "🏅",
    title: "Достижения и рост",
    text: "Награды за проекты, участие и заполненный профиль — мотивация, которую видно в резюме.",
  },
];

const testimonials = [
  {
    quote:
      "Наконец-то место, где можно потрогать командную разработку без стажировки в корпорации.",
    author: "Алиса",
    role: "Frontend-разработчик",
    avatar: "🦊",
  },
  {
    quote:
      "Запустил кастомный проект и за неделю собрал команду из пяти человек. Удобнее, чем искать в чатах.",
    author: "Боб",
    role: "Автор проекта",
    avatar: "🐻",
  },
  {
    quote:
      "Заполнила профиль на 100% — получила награду и заметно больше откликов на заявки.",
    author: "Катя",
    role: "UI/UX дизайнер",
    avatar: "🐰",
  },
];

const faq = [
  {
    q: "Нужен ли опыт, чтобы начать?",
    a: "Нет. Есть проекты для новичков и слоты с разным уровнем. Главное — заполненный профиль и мотивация.",
  },
  {
    q: "Чем базовый проект отличается от кастомного?",
    a: "Базовый — идея от платформы, вы выбираете формат (с ИИ или без). Кастомный — ваша идея и ТЗ, вы автор.",
  },
  {
    q: "Что такое звёзды?",
    a: "Внутренняя валюта: 3 при регистрации, −2 за создание проекта, −1 за участие. Пополнение доступно в профиле.",
  },
];
</script>

<template>
  <section id="how" class="relative z-10 bg-peach-50/50 py-20 dark:bg-white/[0.02]">
    <div class="mx-auto max-w-6xl px-6">
      <!-- How it works -->
      <div class="mb-20 text-center">
        <span class="chip mb-4">Как это работает</span>
        <h2 class="text-3xl font-extrabold md:text-4xl">Четыре шага до первого проекта</h2>
        <p class="mx-auto mt-3 max-w-xl text-muted">
          Простой путь от регистрации до работы в команде — без лишней бюрократии.
        </p>
      </div>

      <div class="mb-24 grid gap-6 sm:grid-cols-2 lg:grid-cols-4">
        <div
          v-for="step in steps"
          :key="step.num"
          class="card group relative overflow-hidden p-6 transition-transform duration-300 hover:-translate-y-1"
        >
          <span
            class="absolute -right-2 -top-2 text-6xl font-extrabold text-peach-100 transition-colors group-hover:text-peach-200 dark:text-white/5"
          >
            {{ step.num }}
          </span>
          <span class="mb-3 block text-3xl">{{ step.icon }}</span>
          <h3 class="mb-2 text-lg font-extrabold">{{ step.title }}</h3>
          <p class="text-sm text-muted">{{ step.text }}</p>
        </div>
      </div>

      <!-- Benefits -->
      <div id="benefits" class="mb-24">
        <div class="mb-10 text-center">
          <span class="chip mb-4">Преимущества</span>
          <h2 class="text-3xl font-extrabold">Почему выбирают PrettyPet</h2>
        </div>
        <div class="grid gap-6 md:grid-cols-2">
          <div
            v-for="b in benefits"
            :key="b.title"
            class="card flex gap-4 p-6"
          >
            <span class="flex h-12 w-12 shrink-0 items-center justify-center rounded-2xl bg-peach-100 text-2xl dark:bg-white/10">
              {{ b.icon }}
            </span>
            <div>
              <h3 class="mb-1 font-extrabold">{{ b.title }}</h3>
              <p class="text-sm text-muted">{{ b.text }}</p>
            </div>
          </div>
        </div>
      </div>

      <!-- Testimonials -->
      <div class="mb-24">
        <div class="mb-10 text-center">
          <span class="chip mb-4">Отзывы</span>
          <h2 class="text-3xl font-extrabold">Что говорят участники</h2>
        </div>
        <div class="grid gap-6 md:grid-cols-3">
          <blockquote
            v-for="t in testimonials"
            :key="t.author"
            class="card flex flex-col p-6"
          >
            <p class="mb-4 flex-1 text-sm italic leading-relaxed text-muted">
              «{{ t.quote }}»
            </p>
            <footer class="flex items-center gap-3 border-t border-black/5 pt-4 dark:border-white/5">
              <span class="flex h-10 w-10 items-center justify-center rounded-full bg-peach-100 text-xl dark:bg-white/10">
                {{ t.avatar }}
              </span>
              <div>
                <p class="font-bold">{{ t.author }}</p>
                <p class="text-xs text-muted">{{ t.role }}</p>
              </div>
            </footer>
          </blockquote>
        </div>
      </div>

      <!-- FAQ -->
      <div id="faq" class="mb-16">
        <div class="mb-10 text-center">
          <span class="chip mb-4">FAQ</span>
          <h2 class="text-3xl font-extrabold">Частые вопросы</h2>
        </div>
        <div class="mx-auto max-w-2xl space-y-4">
          <details
            v-for="item in faq"
            :key="item.q"
            class="card group p-5"
          >
            <summary class="cursor-pointer list-none font-bold marker:content-none">
              <span class="flex items-center justify-between gap-2">
                {{ item.q }}
                <span class="text-peach-500 transition-transform group-open:rotate-45">+</span>
              </span>
            </summary>
            <p class="mt-3 text-sm text-muted">{{ item.a }}</p>
          </details>
        </div>
      </div>

      <!-- Final CTA -->
      <div
        id="cta"
        class="card overflow-hidden bg-gradient-to-br from-peach-500 to-peach-600 p-10 text-center text-white shadow-lg"
      >
        <h2 class="text-3xl font-extrabold">Готов начать практику?</h2>
        <p class="mx-auto mt-3 max-w-md text-peach-100">
          Присоединяйся к сообществу, где pet-проекты становятся ступенькой в
          настоящую IT-карьеру. Регистрация бесплатна — 3 звезды в подарок.
        </p>
        <div class="mt-8 flex flex-wrap justify-center gap-4">
          <router-link
            to="/register"
            class="inline-flex items-center justify-center rounded-full bg-white px-8 py-3 font-bold text-peach-600 shadow-md transition-transform hover:-translate-y-0.5"
          >
            Создать аккаунт
          </router-link>
          <a
            href="#top"
            class="inline-flex items-center justify-center rounded-full border-2 border-white/40 px-8 py-3 font-bold text-white transition-colors hover:bg-white/10"
          >
            Войти
          </a>
        </div>
      </div>
    </div>
  </section>
</template>
