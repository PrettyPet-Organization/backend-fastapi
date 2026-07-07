<script setup lang="ts">
import { reactive, ref } from "vue";
import { useRouter } from "vue-router";

import { projectsApi } from "@/api";
import { apiErrorMessage } from "@/api/client";
import { useAuthStore } from "@/stores/auth";

const router = useRouter();
const auth = useAuthStore();

const error = ref("");
const submitting = ref(false);

const form = reactive({
  title: "",
  description: "",
  project_type: "basic" as "basic" | "custom",
  dev_format: "with_ai" as "with_ai" | "without_ai",
  participants_min: 2,
  participants_max: 6,
  idea: "",
  tech_spec: "",
  start_date: "",
});

const roles = ref<{ role_name: string; needed_count: number }[]>([
  { role_name: "Frontend", needed_count: 1 },
  { role_name: "Backend", needed_count: 1 },
]);

function addRole() {
  roles.value.push({ role_name: "", needed_count: 1 });
}
function removeRole(i: number) {
  roles.value.splice(i, 1);
}

async function submit() {
  error.value = "";
  if ((auth.user?.balance_stars ?? 0) < 2) {
    error.value = "Для создания проекта нужно 2 звезды. Пополните баланс в профиле.";
    return;
  }
  submitting.value = true;
  try {
    const payload: Record<string, unknown> = {
      title: form.title,
      description: form.description,
      project_type: form.project_type,
      participants_min: form.participants_min,
      participants_max: form.participants_max,
      start_date: new Date(form.start_date).toISOString(),
      role_slots: roles.value.filter((r) => r.role_name.trim()),
    };
    if (form.project_type === "basic") {
      payload.dev_format = form.dev_format;
    } else {
      payload.idea = form.idea;
      payload.tech_spec = form.tech_spec;
    }
    const project = await projectsApi.create(payload);
    await auth.fetchUser();
    router.push({ name: "project", params: { id: project.id } });
  } catch (e) {
    error.value = apiErrorMessage(e, "Не удалось создать проект");
  } finally {
    submitting.value = false;
  }
}

const minDate = new Date().toISOString().slice(0, 16);
const maxDate = new Date(Date.now() + 15 * 86400000).toISOString().slice(0, 16);
</script>

<template>
  <div class="mx-auto max-w-2xl space-y-6">
    <h1 class="text-3xl font-extrabold">Создание проекта ✨</h1>
    <p class="text-muted">Создание проекта стоит ⭐2. Старт — не позже чем через 15 дней.</p>

    <form class="card space-y-5 p-7" @submit.prevent="submit">
      <!-- Type -->
      <div>
        <label class="label">Тип проекта</label>
        <div class="flex gap-2">
          <button
            type="button"
            class="flex-1"
            :class="form.project_type === 'basic' ? 'btn-primary' : 'btn-soft'"
            @click="form.project_type = 'basic'"
          >
            Базовый
          </button>
          <button
            type="button"
            class="flex-1"
            :class="form.project_type === 'custom' ? 'btn-primary' : 'btn-soft'"
            @click="form.project_type = 'custom'"
          >
            Кастомный
          </button>
        </div>
      </div>

      <div>
        <label class="label">Название *</label>
        <input v-model="form.title" required minlength="3" class="input" />
      </div>
      <div>
        <label class="label">Описание</label>
        <textarea v-model="form.description" rows="3" class="input"></textarea>
      </div>

      <!-- Basic-only -->
      <div v-if="form.project_type === 'basic'">
        <label class="label">Формат разработки</label>
        <div class="flex gap-2">
          <button
            type="button"
            class="flex-1"
            :class="form.dev_format === 'with_ai' ? 'btn-primary' : 'btn-soft'"
            @click="form.dev_format = 'with_ai'"
          >
            С ИИ
          </button>
          <button
            type="button"
            class="flex-1"
            :class="form.dev_format === 'without_ai' ? 'btn-primary' : 'btn-soft'"
            @click="form.dev_format = 'without_ai'"
          >
            Без ИИ
          </button>
        </div>
      </div>

      <!-- Custom-only -->
      <template v-else>
        <div>
          <label class="label">Идея проекта</label>
          <textarea v-model="form.idea" rows="3" class="input"></textarea>
        </div>
        <div>
          <label class="label">ТЗ (если есть)</label>
          <textarea v-model="form.tech_spec" rows="3" class="input"></textarea>
        </div>
      </template>

      <div class="grid grid-cols-2 gap-3">
        <div>
          <label class="label">Участников от</label>
          <input v-model.number="form.participants_min" type="number" min="2" max="10" class="input" />
        </div>
        <div>
          <label class="label">Участников до</label>
          <input v-model.number="form.participants_max" type="number" min="2" max="10" class="input" />
        </div>
      </div>

      <div>
        <label class="label">Дата старта *</label>
        <input
          v-model="form.start_date"
          type="datetime-local"
          required
          :min="minDate"
          :max="maxDate"
          class="input"
        />
      </div>

      <!-- Roles -->
      <div>
        <label class="label">Роли и слоты</label>
        <div class="space-y-2">
          <div v-for="(r, i) in roles" :key="i" class="flex gap-2">
            <input v-model="r.role_name" class="input" placeholder="Например, Backend" />
            <input v-model.number="r.needed_count" type="number" min="1" max="10" class="input w-24" />
            <button type="button" class="btn-ghost !px-3" @click="removeRole(i)">✕</button>
          </div>
        </div>
        <button type="button" class="btn-ghost mt-2 !py-1.5" @click="addRole">+ Добавить роль</button>
      </div>

      <p v-if="error" class="rounded-2xl bg-rose-50 px-4 py-2 text-sm font-semibold text-rose-600 dark:bg-rose-500/10">
        {{ error }}
      </p>
      <button class="btn-primary w-full" :disabled="submitting">
        {{ submitting ? "Создаём..." : "Создать проект · ⭐2" }}
      </button>
    </form>
  </div>
</template>
