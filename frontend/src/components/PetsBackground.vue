<script setup lang="ts">
const PETS = ["🐶", "🐱", "🐰", "🦊", "🐹", "🐼", "🐨", "🐧", "🐢", "🦆"];

const pets = Array.from({ length: 10 }).map((_, i) => {
  const emoji = PETS[i % PETS.length];
  const top = 6 + Math.random() * 84;
  const duration = 16 + Math.random() * 22;
  const delay = -Math.random() * duration;
  const size = 1.6 + Math.random() * 2;
  return { emoji, top, duration, delay, size, key: i };
});
</script>

<template>
  <div class="pets-bg" aria-hidden="true">
    <span
      v-for="p in pets"
      :key="p.key"
      class="pet"
      :style="{
        top: p.top + 'vh',
        animationDuration: p.duration + 's',
        animationDelay: p.delay + 's',
        fontSize: p.size + 'rem',
      }"
    >
      <span class="pet-bob">{{ p.emoji }}</span>
    </span>
  </div>
</template>
