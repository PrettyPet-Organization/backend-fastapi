<script setup lang="ts">
const roles = [
  { name: "Frontend", icon: "🎨", color: "from-sky-400/20 to-sky-600/10" },
  { name: "Backend", icon: "⚙️", color: "from-violet-400/20 to-violet-600/10" },
  { name: "Fullstack", icon: "🔧", color: "from-indigo-400/20 to-indigo-600/10" },
  { name: "UI/UX Design", icon: "✏️", color: "from-pink-400/20 to-pink-600/10" },
  { name: "Аналитик", icon: "📊", color: "from-emerald-400/20 to-emerald-600/10" },
  { name: "QA / Тестирование", icon: "🔍", color: "from-amber-400/20 to-amber-600/10" },
  { name: "DevOps", icon: "🚀", color: "from-cyan-400/20 to-cyan-600/10" },
  { name: "Data Science", icon: "🧠", color: "from-fuchsia-400/20 to-fuchsia-600/10" },
  { name: "Mobile", icon: "📱", color: "from-blue-400/20 to-blue-600/10" },
  { name: "Product Manager", icon: "📋", color: "from-orange-400/20 to-orange-600/10" },
  { name: "Project Manager", icon: "🗂️", color: "from-lime-400/20 to-lime-600/10" },
  { name: "ML Engineer", icon: "🤖", color: "from-purple-400/20 to-purple-600/10" },
  { name: "Security", icon: "🛡️", color: "from-rose-400/20 to-rose-600/10" },
  { name: "Game Dev", icon: "🎮", color: "from-red-400/20 to-red-600/10" },
  { name: "Technical Writer", icon: "📝", color: "from-teal-400/20 to-teal-600/10" },
  { name: "SRE", icon: "🌐", color: "from-slate-400/20 to-slate-600/10" },
];

const row1 = roles;
const row2 = [...roles.slice(8), ...roles.slice(0, 8)];
</script>

<template>
  <section id="roles" class="relative z-10 overflow-hidden py-20">
    <div class="mx-auto max-w-6xl px-6">
      <div class="mb-12 text-center">
        <span class="chip mb-4">Направления</span>
        <h2 class="text-3xl font-extrabold md:text-4xl">
          Найди свою роль в команде
        </h2>
        <p class="mx-auto mt-3 max-w-2xl text-muted">
          На PrettyPet собираются проекты с разными слотами — от дизайна до
          машинного обучения. Выбирай направление, откликайся и прокачивайся в
          реальной командной среде.
        </p>
      </div>
    </div>

    <div class="roles-marquee space-y-4" aria-hidden="true">
      <div class="roles-track roles-track--left">
        <div class="roles-track-inner">
          <span
            v-for="(role, i) in [...row1, ...row1]"
            :key="'r1-' + i"
            class="role-chip bg-gradient-to-br"
            :class="role.color"
          >
            <span class="text-xl">{{ role.icon }}</span>
            {{ role.name }}
          </span>
        </div>
      </div>
      <div class="roles-track roles-track--right">
        <div class="roles-track-inner">
          <span
            v-for="(role, i) in [...row2, ...row2]"
            :key="'r2-' + i"
            class="role-chip bg-gradient-to-br"
            :class="role.color"
          >
            <span class="text-xl">{{ role.icon }}</span>
            {{ role.name }}
          </span>
        </div>
      </div>
    </div>

    <div class="mx-auto mt-10 max-w-4xl px-6">
      <div class="grid gap-4 sm:grid-cols-3">
        <div class="card p-5 text-center">
          <p class="text-3xl font-extrabold text-peach-500">16+</p>
          <p class="text-sm text-muted">направлений в проектах</p>
        </div>
        <div class="card p-5 text-center">
          <p class="text-3xl font-extrabold text-peach-500">2–10</p>
          <p class="text-sm text-muted">человек в команде</p>
        </div>
        <div class="card p-5 text-center">
          <p class="text-3xl font-extrabold text-peach-500">∞</p>
          <p class="text-sm text-muted">возможностей для практики</p>
        </div>
      </div>
    </div>
  </section>
</template>

<style scoped>
.roles-marquee {
  mask-image: linear-gradient(
    to right,
    transparent,
    black 8%,
    black 92%,
    transparent
  );
}

.roles-track {
  display: flex;
  overflow: hidden;
  width: 100%;
}

.roles-track-inner {
  display: flex;
  gap: 1rem;
  width: max-content;
  padding: 0.25rem 0;
}

.roles-track--left .roles-track-inner {
  animation: marquee-left 45s linear infinite;
}

.roles-track--right .roles-track-inner {
  animation: marquee-right 50s linear infinite;
}

.role-chip {
  display: inline-flex;
  align-items: center;
  gap: 0.5rem;
  white-space: nowrap;
  border-radius: 9999px;
  padding: 0.75rem 1.25rem;
  font-size: 0.95rem;
  font-weight: 700;
  box-shadow: 0 4px 20px -8px rgba(80, 50, 20, 0.2);
  border: 1px solid rgba(0, 0, 0, 0.04);
}

@keyframes marquee-left {
  0% {
    transform: translateX(0);
  }
  100% {
    transform: translateX(-50%);
  }
}

@keyframes marquee-right {
  0% {
    transform: translateX(-50%);
  }
  100% {
    transform: translateX(0);
  }
}

@media (prefers-reduced-motion: reduce) {
  .roles-track-inner {
    animation: none;
    flex-wrap: wrap;
    justify-content: center;
    width: 100%;
    max-width: 56rem;
    margin: 0 auto;
    padding: 0 1.5rem;
  }
  .roles-marquee {
    mask-image: none;
  }
}
</style>
