<script setup lang="ts">
import { ref } from "vue";
import { useRouter } from "vue-router";

import { usersApi } from "@/api";
import { useAuthStore } from "@/stores/auth";
import { useThemeStore } from "@/stores/theme";

const auth = useAuthStore();
const theme = useThemeStore();
const router = useRouter();
const saving = ref(false);

async function toggleHidden() {
  if (!auth.user) return;
  saving.value = true;
  try {
    const profile = await usersApi.update({ is_hidden: !auth.user.is_hidden });
    auth.setUser(profile);
  } finally {
    saving.value = false;
  }
}

function logout() {
  auth.logout();
  router.push({ name: "landing" });
}
</script>

<template>
  <div v-if="auth.user" class="mx-auto max-w-2xl space-y-6">
    <h1 class="text-3xl font-extrabold">Настройки ⚙️</h1>

    <div class="card flex items-center justify-between p-6">
      <div>
        <h2 class="font-bold">Тема оформления</h2>
        <p class="text-sm text-muted">Светлая или тёмная</p>
      </div>
      <button class="btn-soft" @click="theme.toggle()">
        {{ theme.theme === "dark" ? "🌙 Тёмная" : "☀️ Светлая" }}
      </button>
    </div>

    <div v-if="auth.user.account_type === 'legal'" class="card flex items-center justify-between p-6">
      <div>
        <h2 class="font-bold">Скрытый профиль</h2>
        <p class="text-sm text-muted">Доступно для юридических лиц</p>
      </div>
      <button class="btn-soft" :disabled="saving" @click="toggleHidden">
        {{ auth.user.is_hidden ? "Скрыт" : "Виден" }}
      </button>
    </div>

    <div class="card flex items-center justify-between p-6">
      <div>
        <h2 class="font-bold">Аккаунт</h2>
        <p class="text-sm text-muted">{{ auth.user.email }}</p>
      </div>
      <button class="btn-ghost text-rose-500" @click="logout">Выйти</button>
    </div>
  </div>
</template>
