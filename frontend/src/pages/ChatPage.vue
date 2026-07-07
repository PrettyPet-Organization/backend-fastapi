<script setup lang="ts">
import { computed, nextTick, onUnmounted, ref, watch } from "vue";
import { useRoute, useRouter } from "vue-router";

import { chatApi } from "@/api";
import { tokenStore } from "@/api/client";
import { useAuthStore } from "@/stores/auth";
import type { Conversation, Message } from "@/types";

const route = useRoute();
const router = useRouter();
const auth = useAuthStore();

const conversations = ref<Conversation[]>([]);
const messages = ref<Message[]>([]);
const draft = ref("");
const socket = ref<WebSocket | null>(null);
const listEl = ref<HTMLElement | null>(null);

const activeId = computed(() =>
  route.params.id ? Number(route.params.id) : null
);

async function loadList() {
  conversations.value = await chatApi.mine();
}

function scrollDown() {
  nextTick(() => {
    if (listEl.value) listEl.value.scrollTop = listEl.value.scrollHeight;
  });
}

function closeSocket() {
  socket.value?.close();
  socket.value = null;
}

async function openConversation(id: number) {
  closeSocket();
  const conv = await chatApi.get(id);
  messages.value = conv.messages;
  scrollDown();

  const proto = window.location.protocol === "https:" ? "wss" : "ws";
  const url = `${proto}://${window.location.host}/ws/chat/${id}?token=${tokenStore.access}`;
  const ws = new WebSocket(url);
  ws.onmessage = (event) => {
    const msg = JSON.parse(event.data) as Message;
    if (!messages.value.some((m) => m.id === msg.id)) {
      messages.value.push(msg);
      scrollDown();
    }
  };
  socket.value = ws;
}

async function send() {
  const body = draft.value.trim();
  if (!body || !activeId.value) return;
  draft.value = "";
  if (socket.value && socket.value.readyState === WebSocket.OPEN) {
    socket.value.send(JSON.stringify({ body }));
  } else {
    const msg = await chatApi.send(activeId.value, body);
    messages.value.push(msg);
    scrollDown();
  }
}

function select(id: number) {
  router.push(`/app/chat/${id}`);
}

watch(
  activeId,
  (id) => {
    if (id) openConversation(id);
    else {
      closeSocket();
      messages.value = [];
    }
  },
  { immediate: true }
);

loadList();
onUnmounted(closeSocket);
</script>

<template>
  <div class="grid h-[calc(100vh-7rem)] gap-4 md:grid-cols-3">
    <!-- Conversation list -->
    <div class="card overflow-y-auto p-3 md:col-span-1" :class="{ 'hidden md:block': activeId }">
      <h2 class="px-2 py-2 text-lg font-extrabold">Сообщения 💬</h2>
      <p v-if="!conversations.length" class="px-2 py-6 text-center text-sm text-muted">
        Нет диалогов. Они появятся после подачи заявки.
      </p>
      <button
        v-for="c in conversations"
        :key="c.id"
        class="block w-full rounded-2xl px-3 py-3 text-left hover:bg-peach-100/60 dark:hover:bg-white/5"
        :class="{ 'bg-peach-100/70 dark:bg-white/10': c.id === activeId }"
        @click="select(c.id)"
      >
        <p class="font-bold">Проект #{{ c.project_id }}</p>
        <p class="truncate text-sm text-muted">
          {{ c.messages.length ? c.messages[c.messages.length - 1].body : "Нет сообщений" }}
        </p>
      </button>
    </div>

    <!-- Active conversation -->
    <div class="card flex flex-col md:col-span-2" :class="{ 'hidden md:flex': !activeId }">
      <div v-if="!activeId" class="flex flex-1 items-center justify-center text-muted">
        Выберите диалог
      </div>
      <template v-else>
        <div class="flex items-center gap-2 border-b border-black/5 p-4 dark:border-white/5">
          <button class="btn-ghost !px-2 md:hidden" @click="router.push('/app/chat')">←</button>
          <span class="font-bold">Чат проекта #{{ conversations.find((c) => c.id === activeId)?.project_id }}</span>
        </div>

        <div ref="listEl" class="flex-1 space-y-3 overflow-y-auto p-4">
          <div
            v-for="m in messages"
            :key="m.id"
            class="flex"
            :class="m.message_type === 'system' ? 'justify-center' : m.sender_id === auth.user?.id ? 'justify-end' : 'justify-start'"
          >
            <div
              v-if="m.message_type === 'system'"
              class="rounded-full bg-warmgray-100 px-4 py-1 text-xs text-muted dark:bg-white/10"
            >
              {{ m.body }}
            </div>
            <div
              v-else
              class="max-w-[75%] rounded-2xl px-4 py-2"
              :class="m.sender_id === auth.user?.id ? 'bg-peach-500 text-white' : 'bg-peach-100 text-ink dark:bg-white/10'"
            >
              {{ m.body }}
            </div>
          </div>
        </div>

        <form class="flex gap-2 border-t border-black/5 p-3 dark:border-white/5" @submit.prevent="send">
          <input v-model="draft" class="input" placeholder="Сообщение..." />
          <button class="btn-primary">▶</button>
        </form>
      </template>
    </div>
  </div>
</template>
