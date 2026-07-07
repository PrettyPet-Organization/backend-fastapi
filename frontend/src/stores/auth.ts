import { defineStore } from "pinia";

import { authApi, usersApi } from "@/api";
import { tokenStore } from "@/api/client";
import type { ProfileCompletion, UserProfile } from "@/types";

interface AuthState {
  user: UserProfile | null;
  completion: ProfileCompletion | null;
  loading: boolean;
}

export const useAuthStore = defineStore("auth", {
  state: (): AuthState => ({
    user: null,
    completion: null,
    loading: false,
  }),
  getters: {
    isAuthenticated: (state) => !!state.user || !!tokenStore.access,
    isAdmin: (state) =>
      !!state.user &&
      state.user.roles.some((r) => r === "moderator" || r === "developer"),
    isModerator: (state) =>
      !!state.user && state.user.roles.includes("moderator"),
  },
  actions: {
    async login(email: string, password: string) {
      const tokens = await authApi.login(email, password);
      tokenStore.set(tokens.access_token, tokens.refresh_token);
      await this.fetchUser();
    },
    async register(payload: Record<string, unknown>) {
      const tokens = await authApi.register(payload);
      tokenStore.set(tokens.access_token, tokens.refresh_token);
      await this.fetchUser();
    },
    async fetchUser() {
      if (!tokenStore.access) {
        this.user = null;
        return;
      }
      this.loading = true;
      try {
        this.user = await usersApi.me();
        this.completion = await usersApi.completion();
      } catch {
        this.user = null;
        tokenStore.clear();
      } finally {
        this.loading = false;
      }
    },
    setUser(user: UserProfile) {
      this.user = user;
    },
    async refreshCompletion() {
      try {
        this.completion = await usersApi.completion();
      } catch {
        /* ignore */
      }
    },
    logout() {
      tokenStore.clear();
      this.user = null;
      this.completion = null;
    },
  },
});
