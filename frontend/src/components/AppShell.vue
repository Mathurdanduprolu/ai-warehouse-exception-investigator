<script setup>
import Sidebar from './Sidebar.vue'

defineProps({
  activePage: { type: String, required: true },
  health: { type: Object, default: null }
})

defineEmits(['navigate'])
</script>

<template>
  <div class="flex min-h-screen bg-panel">
    <Sidebar :active-page="activePage" :health="health" @navigate="$emit('navigate', $event)" />
    <main class="min-w-0 flex-1">
      <slot />
    </main>
  </div>
</template>

