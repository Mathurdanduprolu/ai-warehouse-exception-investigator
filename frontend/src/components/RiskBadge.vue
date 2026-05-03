<script setup>
defineProps({
  value: { type: String, default: 'MEDIUM' }
})
</script>

<template>
  <span class="badge" :class="`risk-${value}`">{{ value }}</span>
</template>

