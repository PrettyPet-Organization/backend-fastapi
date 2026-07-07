/** @type {import('tailwindcss').Config} */
export default {
  darkMode: "class",
  content: ["./index.html", "./src/**/*.{vue,js,ts,jsx,tsx}"],
  theme: {
    extend: {
      colors: {
        cream: "rgb(var(--c-cream) / <alpha-value>)",
        surface: "rgb(var(--c-surface) / <alpha-value>)",
        ink: "rgb(var(--c-ink) / <alpha-value>)",
        muted: "rgb(var(--c-muted) / <alpha-value>)",
        peach: {
          50: "#fff6f0",
          100: "#ffe9db",
          200: "#ffd0b0",
          300: "#ffb182",
          400: "#ff8f54",
          500: "#f97316",
          600: "#e25c0b",
          700: "#bb470a",
        },
        warmgray: {
          50: "#faf7f4",
          100: "#f2ece6",
          200: "#e4d9cf",
          800: "#3b322c",
          900: "#241e1a",
        },
      },
      borderRadius: {
        xl2: "1.25rem",
        "3xl": "1.75rem",
      },
      boxShadow: {
        soft: "0 10px 30px -12px rgba(80, 50, 20, 0.25)",
      },
      fontFamily: {
        sans: ["Nunito", "ui-sans-serif", "system-ui", "sans-serif"],
      },
      transitionTimingFunction: {
        smooth: "cubic-bezier(0.22, 1, 0.36, 1)",
      },
    },
  },
  plugins: [],
};
