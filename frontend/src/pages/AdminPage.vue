<script setup lang="ts">
import { onMounted, reactive, ref } from "vue";

import { adminApi } from "@/api";
import type { ProjectShort } from "@/types";

interface AdminUser {
  id: string;
  email: string;
  username: string;
  is_active: boolean;
  is_hidden: boolean;
  balance_stars: number;
}
interface AdminNews {
  id: number;
  title: string;
  body: string;
  is_published: boolean;
  created_at: string;
}

const tab = ref<"users" | "projects" | "news">("users");
const users = ref<AdminUser[]>([]);
const projects = ref<ProjectShort[]>([]);
const news = ref<AdminNews[]>([]);

const newsForm = reactive({ title: "", body: "" });

async function loadUsers() {
  users.value = await adminApi.users();
}
async function loadProjects() {
  projects.value = await adminApi.projects();
}
async function loadNews() {
  news.value = await adminApi.news();
}

async function toggleActive(u: AdminUser) {
  await adminApi.setActive(u.id, !u.is_active);
  await loadUsers();
}
async function deleteUser(u: AdminUser) {
  if (!confirm(`Удалить пользователя ${u.username}?`)) return;
  await adminApi.deleteUser(u.id);
  await loadUsers();
}
async function giveStars(u: AdminUser) {
  await adminApi.adjustStars(u.id, 1);
  await loadUsers();
}
async function deleteProject(p: ProjectShort) {
  if (!confirm(`Удалить проект «${p.title}»?`)) return;
  await adminApi.deleteProject(p.id);
  await loadProjects();
}
async function createNews() {
  if (!newsForm.title) return;
  await adminApi.createNews({ ...newsForm, is_published: true });
  newsForm.title = "";
  newsForm.body = "";
  await loadNews();
}
async function deleteNews(n: AdminNews) {
  await adminApi.deleteNews(n.id);
  await loadNews();
}

onMounted(() => {
  loadUsers();
  loadProjects();
  loadNews();
});
</script>

<template>
  <div class="space-y-6">
    <h1 class="text-3xl font-extrabold">Админка 🛡️</h1>

    <div class="flex gap-2">
      <button :class="tab === 'users' ? 'btn-primary' : 'btn-soft'" @click="tab = 'users'">Пользователи</button>
      <button :class="tab === 'projects' ? 'btn-primary' : 'btn-soft'" @click="tab = 'projects'">Проекты</button>
      <button :class="tab === 'news' ? 'btn-primary' : 'btn-soft'" @click="tab = 'news'">Новости</button>
    </div>

    <!-- Users -->
    <div v-if="tab === 'users'" class="card divide-y divide-black/5 p-4 dark:divide-white/5">
      <div v-for="u in users" :key="u.id" class="flex flex-wrap items-center justify-between gap-2 py-3">
        <div>
          <p class="font-bold">{{ u.username }} <span class="text-sm text-muted">({{ u.email }})</span></p>
          <p class="text-sm text-muted">⭐ {{ u.balance_stars }} · {{ u.is_active ? "активен" : "заблокирован" }}</p>
        </div>
        <div class="flex gap-2">
          <button class="btn-ghost !py-1.5" @click="giveStars(u)">+⭐</button>
          <button class="btn-soft !py-1.5" @click="toggleActive(u)">
            {{ u.is_active ? "Заблокировать" : "Разблокировать" }}
          </button>
          <button class="btn-ghost !py-1.5 text-rose-500" @click="deleteUser(u)">Удалить</button>
        </div>
      </div>
    </div>

    <!-- Projects -->
    <div v-if="tab === 'projects'" class="card divide-y divide-black/5 p-4 dark:divide-white/5">
      <div v-for="p in projects" :key="p.id" class="flex items-center justify-between py-3">
        <div>
          <p class="font-bold">{{ p.title }}</p>
          <p class="text-sm text-muted">{{ p.status }} · {{ p.participants_count }} участников</p>
        </div>
        <div class="flex gap-2">
          <router-link :to="`/app/projects/${p.id}`" class="btn-ghost !py-1.5">Открыть</router-link>
          <button class="btn-ghost !py-1.5 text-rose-500" @click="deleteProject(p)">Удалить</button>
        </div>
      </div>
    </div>

    <!-- News -->
    <div v-if="tab === 'news'" class="space-y-4">
      <div class="card space-y-3 p-6">
        <h2 class="font-bold">Добавить новость</h2>
        <input v-model="newsForm.title" class="input" placeholder="Заголовок" />
        <textarea v-model="newsForm.body" rows="3" class="input" placeholder="Текст"></textarea>
        <button class="btn-primary" @click="createNews">Опубликовать</button>
      </div>
      <div class="card divide-y divide-black/5 p-4 dark:divide-white/5">
        <div v-for="n in news" :key="n.id" class="flex items-center justify-between py-3">
          <div>
            <p class="font-bold">{{ n.title }}</p>
            <p class="text-sm text-muted">{{ new Date(n.created_at).toLocaleDateString("ru") }}</p>
          </div>
          <button class="btn-ghost !py-1.5 text-rose-500" @click="deleteNews(n)">Удалить</button>
        </div>
      </div>
    </div>
  </div>
</template>
