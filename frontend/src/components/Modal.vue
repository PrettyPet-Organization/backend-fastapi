<script setup lang="ts">
defineProps<{ title?: string }>();
const emit = defineEmits<{ (e: "close"): void }>();
</script>

<template>
  <transition name="modal">
    <div
      class="fixed inset-0 z-50 flex items-center justify-center bg-black/40 p-4 backdrop-blur-sm"
      @click.self="emit('close')"
    >
      <div class="card w-full max-w-lg p-6">
        <div class="mb-4 flex items-center justify-between">
          <h3 class="text-xl font-extrabold">{{ title }}</h3>
          <button class="btn-ghost h-9 w-9 !px-0" @click="emit('close')">✕</button>
        </div>
        <slot />
      </div>
    </div>
  </transition>
</template>

<style scoped>
.modal-enter-active,
.modal-leave-active {
  transition: opacity 0.2s ease;
}
.modal-enter-from,
.modal-leave-to {
  opacity: 0;
}
</style>
