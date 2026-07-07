<script setup lang="ts">
import { useThemeStore } from "@/stores/theme";

const theme = useThemeStore();
</script>

<template>
  <button
    class="btn-ghost h-10 w-10 !px-0"
    :title="theme.theme === 'dark' ? 'Светлая тема' : 'Тёмная тема'"
    @click="theme.toggle()"
  >
    <span v-if="theme.theme === 'dark'">🌙</span>
    <span v-else>☀️</span>
  </button>
</template>
