<script setup lang="ts">
import type { Award } from "@/types";

const props = defineProps<{ award: Award }>();

const ICONS: Record<string, string> = {
  trophy: "🏆",
  medal: "🥇",
  rocket: "🚀",
  handshake: "🤝",
  crown: "👑",
  shield: "🛡️",
};

const TIER_RING: Record<string, string> = {
  gold: "ring-amber-300 bg-amber-100/70 dark:bg-amber-400/10",
  silver: "ring-slate-300 bg-slate-100/70 dark:bg-slate-400/10",
  bronze: "ring-orange-300 bg-orange-100/70 dark:bg-orange-400/10",
};

const icon = ICONS[props.award.icon] ?? "🏅";
const ring = TIER_RING[props.award.tier] ?? TIER_RING.bronze;
</script>

<template>
  <div
    class="flex flex-col items-center gap-1 rounded-2xl p-3 text-center ring-1"
    :class="ring"
    :title="award.description"
  >
    <span class="text-3xl">{{ icon }}</span>
    <span class="text-xs font-bold leading-tight">{{ award.title }}</span>
  </div>
</template>
