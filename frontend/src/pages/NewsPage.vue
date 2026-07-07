<script setup lang="ts">
import { onMounted, ref } from "vue";

import { newsApi } from "@/api";
import type { NewsItem } from "@/types";

const news = ref<NewsItem[]>([]);
const loading = ref(true);

onMounted(async () => {
  try {
    news.value = await newsApi.list();
  } finally {
    loading.value = false;
  }
});
</script>

<template>
  <div class="mx-auto max-w-3xl space-y-6">
    <h1 class="text-3xl font-extrabold">Новости 📰</h1>
    <div v-if="loading" class="text-muted">Загрузка...</div>
    <div v-else-if="!news.length" class="card p-10 text-center text-muted">
      Пока нет новостей
    </div>
    <article v-for="n in news" :key="n.id" class="card overflow-hidden">
      <img v-if="n.cover_url" :src="n.cover_url" class="h-48 w-full object-cover" />
      <div class="p-7">
        <p class="mb-1 text-xs text-muted">{{ new Date(n.created_at).toLocaleDateString("ru") }}</p>
        <h2 class="mb-2 text-2xl font-extrabold">{{ n.title }}</h2>
        <p class="whitespace-pre-line text-muted">{{ n.body }}</p>
      </div>
    </article>
  </div>
</template>
