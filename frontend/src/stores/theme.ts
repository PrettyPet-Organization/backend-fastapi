import { defineStore } from "pinia";

type Theme = "light" | "dark";

export const useThemeStore = defineStore("theme", {
  state: () => ({
    theme: (localStorage.getItem("pp-theme") as Theme) ||
      (window.matchMedia("(prefers-color-scheme: dark)").matches
        ? "dark"
        : "light"),
  }),
  actions: {
    apply() {
      document.documentElement.classList.toggle("dark", this.theme === "dark");
      localStorage.setItem("pp-theme", this.theme);
    },
    toggle() {
      this.theme = this.theme === "dark" ? "light" : "dark";
      this.apply();
    },
  },
});
