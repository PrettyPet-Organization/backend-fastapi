import { defineStore } from "pinia";

import { notificationsApi } from "@/api";
import type { Notification } from "@/types";

export const useNotificationsStore = defineStore("notifications", {
  state: () => ({
    items: [] as Notification[],
    unread: 0,
  }),
  actions: {
    async fetch() {
      this.items = await notificationsApi.list();
      this.unread = this.items.filter((n) => !n.is_read).length;
    },
    async fetchCount() {
      const { count } = await notificationsApi.unreadCount();
      this.unread = count;
    },
    async markRead(id: number) {
      await notificationsApi.read(id);
      const item = this.items.find((n) => n.id === id);
      if (item && !item.is_read) {
        item.is_read = true;
        this.unread = Math.max(0, this.unread - 1);
      }
    },
    async markAll() {
      await notificationsApi.readAll();
      this.items.forEach((n) => (n.is_read = true));
      this.unread = 0;
    },
  },
});
