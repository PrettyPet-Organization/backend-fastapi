<script setup lang="ts">
import { onMounted, reactive, ref } from "vue";

import { projectsApi, type ProjectFilters } from "@/api";
import ProjectCard from "@/components/ProjectCard.vue";
import type { ProjectShort } from "@/types";

const projects = ref<ProjectShort[]>([]);
const total = ref(0);
const loading = ref(false);
const showFilters = ref(false);

const filters = reactive<ProjectFilters>({
  search: "",
  project_type: "",
  status: "recruiting",
  dev_format: "",
  role_name: "",
  page: 1,
  size: 12,
});

async function load() {
  loading.value = true;
  try {
    const params: ProjectFilters = { page: filters.page, size: filters.size };
    if (filters.search) params.search = filters.search;
    if (filters.project_type) params.project_type = filters.project_type;
    if (filters.status) params.status = filters.status;
    if (filters.dev_format) params.dev_format = filters.dev_format;
    if (filters.role_name) params.role_name = filters.role_name;
    const data = await projectsApi.list(params);
    projects.value = data.items;
    total.value = data.total;
  } finally {
    loading.value = false;
  }
}

function applyFilters() {
  filters.page = 1;
  load();
}

function reset() {
  filters.search = "";
  filters.project_type = "";
  filters.status = "";
  filters.dev_format = "";
  filters.role_name = "";
  applyFilters();
}

onMounted(load);
</script>

<template>
  <div class="space-y-6">
    <div class="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
      <div>
        <h1 class="text-3xl font-extrabold">Грядка проектов 🌱</h1>
        <p class="text-muted">Найдено проектов: {{ total }}</p>
      </div>
      <router-link to="/app/create" class="btn-primary">✨ Создать проект</router-link>
    </div>

    <!-- Search + filter toggle -->
    <div class="flex gap-2">
      <input
        v-model="filters.search"
        class="input"
        placeholder="Поиск по названию или описанию..."
        @keyup.enter="applyFilters"
      />
      <button class="btn-soft" @click="applyFilters">Найти</button>
      <button class="btn-ghost" @click="showFilters = !showFilters">⚙️ Фильтры</button>
    </div>

    <!-- Filters -->
    <transition name="fade">
      <div v-if="showFilters" class="card grid gap-4 p-5 sm:grid-cols-2 lg:grid-cols-4">
        <div>
          <label class="label">Тип</label>
          <select v-model="filters.project_type" class="input" @change="applyFilters">
            <option value="">Любой</option>
            <option value="basic">Базовый</option>
            <option value="custom">Кастомный</option>
          </select>
        </div>
        <div>
          <label class="label">Статус</label>
          <select v-model="filters.status" class="input" @change="applyFilters">
            <option value="">Любой</option>
            <option value="recruiting">Набор</option>
            <option value="active">В работе</option>
            <option value="finished">Завершён</option>
          </select>
        </div>
        <div>
          <label class="label">Формат (ИИ)</label>
          <select v-model="filters.dev_format" class="input" @change="applyFilters">
            <option value="">Любой</option>
            <option value="with_ai">С ИИ</option>
            <option value="without_ai">Без ИИ</option>
          </select>
        </div>
        <div>
          <label class="label">Роль</label>
          <input v-model="filters.role_name" class="input" placeholder="Backend..." @keyup.enter="applyFilters" />
        </div>
        <div class="sm:col-span-2 lg:col-span-4">
          <button class="btn-ghost" @click="reset">Сбросить фильтры</button>
        </div>
      </div>
    </transition>

    <!-- Grid -->
    <div v-if="loading" class="py-20 text-center text-muted">Загрузка...</div>
    <div v-else-if="!projects.length" class="card p-12 text-center text-muted">
      Пока нет проектов по вашему запросу. Попробуйте изменить фильтры или создайте свой!
    </div>
    <div v-else class="grid gap-5 sm:grid-cols-2 lg:grid-cols-3">
      <ProjectCard v-for="p in projects" :key="p.id" :project="p" />
    </div>
  </div>
</template>
