<script setup>
defineProps({
  logs: { type: Array, default: () => [] },
  running: { type: Boolean, default: false }
})

const expected = ['Intake', 'Inventory', 'Tasks', 'Rules', 'Root Cause', 'Resolution', 'Supervisor Summary']
</script>

<template>
  <section class="panel p-5">
    <h3 class="mb-4 font-semibold text-slate-950">Agent Timeline</h3>
    <div class="space-y-3">
      <div v-for="(label, index) in expected" :key="label" class="flex items-start gap-3">
        <div
          class="mt-0.5 grid h-7 w-7 shrink-0 place-items-center rounded-full text-xs font-bold"
          :class="logs[index] ? 'bg-emerald-100 text-emerald-700' : running && index === logs.length ? 'bg-cyan-100 text-cyan-700' : 'bg-slate-100 text-slate-500'"
        >
          {{ index + 1 }}
        </div>
        <div class="min-w-0">
          <p class="text-sm font-semibold text-slate-950">{{ label }}</p>
          <p class="text-xs text-slate-500">
            <template v-if="logs[index]">
              {{ logs[index].duration_ms }}ms · {{ Math.round(logs[index].confidence_score * 100) }}%
            </template>
            <template v-else-if="running && index === logs.length">Running</template>
            <template v-else>Pending</template>
          </p>
          <p v-if="logs[index]" class="mt-1 line-clamp-2 text-xs text-slate-600">{{ logs[index].output_summary }}</p>
        </div>
      </div>
    </div>
  </section>
</template>

