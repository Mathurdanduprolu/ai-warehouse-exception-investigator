<script setup>
import RiskBadge from './RiskBadge.vue'

defineProps({
  actions: { type: Array, default: () => [] }
})
</script>

<template>
  <section class="panel p-5">
    <h3 class="mb-4 font-semibold text-slate-950">Action Plan</h3>
    <div v-if="actions.length === 0" class="text-sm text-slate-500">
      No action plan yet.
    </div>
    <div v-else class="space-y-4">
      <div v-for="action in actions" :key="action.action_sequence" class="flex gap-4">
        <div class="grid h-8 w-8 shrink-0 place-items-center rounded-full bg-slate-950 text-sm font-semibold text-white">
          {{ action.action_sequence }}
        </div>
        <div class="min-w-0 flex-1 rounded-lg border border-line p-4">
          <div class="mb-2 flex flex-wrap items-center gap-2">
            <span class="text-sm font-semibold text-slate-950">{{ action.action_type.replaceAll('_', ' ') }}</span>
            <RiskBadge :value="action.risk_level" />
            <span v-if="action.requires_approval" class="badge bg-indigo-50 text-indigo-700 ring-1 ring-indigo-200">Approval required</span>
          </div>
          <p class="text-sm text-slate-700">{{ action.action_description }}</p>
          <p class="mt-2 text-xs text-slate-500">{{ action.expected_impact }}</p>
        </div>
      </div>
    </div>
  </section>
</template>

