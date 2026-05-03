<script setup>
defineProps({
  value: { type: Number, default: 0 }
})
</script>

<template>
  <div>
    <div class="mb-2 flex items-center justify-between text-xs font-semibold text-slate-500">
      <span>Confidence</span>
      <span>{{ Math.round(value * 100) }}%</span>
    </div>
    <div class="h-2 rounded-full bg-slate-100">
      <div class="h-2 rounded-full bg-cyan-500" :style="{ width: `${Math.round(value * 100)}%` }" />
    </div>
  </div>
</template>

