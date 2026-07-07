<script setup lang="ts">
import { useRouter } from "vue-router";

import type { ProjectShort } from "@/types";

const props = defineProps<{ project: ProjectShort }>();
const router = useRouter();

const STATUS_LABELS: Record<string, string> = {
  draft: "Черновик",
  recruiting: "Набор",
  active: "В работе",
  finished: "Завершён",
  expired: "Истёк",
};

const STATUS_STYLES: Record<string, string> = {
  recruiting: "bg-emerald-100 text-emerald-700 dark:bg-emerald-400/10 dark:text-emerald-300",
  active: "bg-sky-100 text-sky-700 dark:bg-sky-400/10 dark:text-sky-300",
  finished: "bg-slate-100 text-slate-600 dark:bg-white/10 dark:text-slate-300",
  expired: "bg-rose-100 text-rose-600 dark:bg-rose-400/10 dark:text-rose-300",
  draft: "bg-amber-100 text-amber-700 dark:bg-amber-400/10 dark:text-amber-300",
};

function open() {
  router.push({ name: "project", params: { id: props.project.id } });
}
</script>

<template>
  <button
    class="card group flex flex-col gap-3 p-5 text-left transition-transform duration-300 ease-smooth hover:-translate-y-1 hover:shadow-lg"
    @click="open"
  >
    <div class="flex items-start justify-between gap-2">
      <h3 class="text-lg font-extrabold leading-snug group-hover:text-peach-600">
        {{ project.title }}
      </h3>
      <span
        class="rounded-full px-3 py-1 text-xs font-bold"
        :class="STATUS_STYLES[project.status]"
      >
        {{ STATUS_LABELS[project.status] }}
      </span>
    </div>
    <div class="mt-auto flex items-center justify-between text-sm text-muted">
      <span class="chip">
        {{ project.project_type === "custom" ? "Кастомный" : "Базовый" }}
      </span>
      <span class="font-semibold" title="Участников: факт / требуется">
        👥 {{ project.participants_count }}/{{
          Math.max(project.needed_count, project.participants_count)
        }}
      </span>
    </div>
  </button>
</template>
