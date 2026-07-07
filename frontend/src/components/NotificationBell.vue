<script setup lang="ts">
import { onMounted, ref } from "vue";
import { useRouter } from "vue-router";

import { useNotificationsStore } from "@/stores/notifications";

const store = useNotificationsStore();
const open = ref(false);
const router = useRouter();

onMounted(() => {
  store.fetch().catch(() => {});
});

function toggle() {
  open.value = !open.value;
  if (open.value) store.fetch().catch(() => {});
}

function go(link: string | null | undefined, id: number) {
  store.markRead(id);
  if (link) {
    if (link.startsWith("/projects/")) {
      router.push("/app" + link);
    } else if (link.startsWith("/chat/")) {
      router.push("/app" + link);
    } else {
      router.push("/app" + link);
    }
  }
  open.value = false;
}
</script>

<template>
  <div class="relative">
    <button class="btn-ghost relative h-10 w-10 !px-0" @click="toggle">
      🔔
      <span
        v-if="store.unread"
        class="absolute -right-0.5 -top-0.5 flex h-5 min-w-5 items-center justify-center rounded-full bg-peach-500 px-1 text-xs font-bold text-white"
      >
        {{ store.unread > 9 ? "9+" : store.unread }}
      </span>
    </button>
    <transition name="fade">
      <div
        v-if="open"
        class="card absolute right-0 z-50 mt-2 max-h-96 w-80 overflow-y-auto p-2"
      >
        <div class="flex items-center justify-between px-2 py-1">
          <span class="font-bold">Уведомления</span>
          <button class="text-xs text-peach-600" @click="store.markAll()">
            Прочитать все
          </button>
        </div>
        <p v-if="!store.items.length" class="px-2 py-6 text-center text-sm text-muted">
          Пока пусто
        </p>
        <button
          v-for="n in store.items"
          :key="n.id"
          class="block w-full rounded-2xl px-3 py-2 text-left hover:bg-peach-100/60 dark:hover:bg-white/5"
          :class="{ 'opacity-60': n.is_read }"
          @click="go(n.link, n.id)"
        >
          <p class="text-sm font-bold">{{ n.title }}</p>
          <p class="text-xs text-muted">{{ n.body }}</p>
        </button>
      </div>
    </transition>
  </div>
</template>
