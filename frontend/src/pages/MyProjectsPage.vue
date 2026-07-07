<script setup lang="ts">
import { onMounted, ref } from "vue";

import { applicationsApi, projectsApi } from "@/api";
import ProjectCard from "@/components/ProjectCard.vue";
import type { Application, ProjectShort } from "@/types";

const projects = ref<ProjectShort[]>([]);
const applications = ref<Application[]>([]);
const loading = ref(true);

const STATUS: Record<string, string> = {
  pending: "На рассмотрении",
  accepted: "Принята",
  rejected: "Отклонена",
};

onMounted(async () => {
  try {
    [projects.value, applications.value] = await Promise.all([
      projectsApi.mine(),
      applicationsApi.mine(),
    ]);
  } finally {
    loading.value = false;
  }
});
</script>

<template>
  <div class="space-y-8">
    <div>
      <h1 class="mb-4 text-3xl font-extrabold">Мои проекты 📁</h1>
      <div v-if="loading" class="text-muted">Загрузка...</div>
      <div v-else-if="!projects.length" class="card p-10 text-center text-muted">
        Вы пока не участвуете в проектах.
        <router-link to="/app" class="font-bold text-peach-600">Найти проект</router-link>
      </div>
      <div v-else class="grid gap-5 sm:grid-cols-2 lg:grid-cols-3">
        <ProjectCard v-for="p in projects" :key="p.id" :project="p" />
      </div>
    </div>

    <div v-if="applications.length">
      <h2 class="mb-4 text-2xl font-extrabold">Мои заявки</h2>
      <div class="space-y-3">
        <div
          v-for="app in applications"
          :key="app.id"
          class="card flex items-center justify-between p-4"
        >
          <div>
            <p class="font-bold">Проект #{{ app.project_id }} · роль {{ app.role_name || "—" }}</p>
            <p class="text-sm text-muted">{{ STATUS[app.status] }}</p>
          </div>
          <div class="flex gap-2">
            <router-link :to="`/app/projects/${app.project_id}`" class="btn-ghost !py-1.5">Проект</router-link>
            <router-link
              v-if="app.conversation_id"
              :to="`/app/chat/${app.conversation_id}`"
              class="btn-soft !py-1.5"
            >
              Чат
            </router-link>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>
