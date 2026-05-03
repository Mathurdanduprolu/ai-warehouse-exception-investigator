<script setup>
import ConfidenceMeter from './ConfidenceMeter.vue'
import RiskBadge from './RiskBadge.vue'

defineProps({
  investigation: { type: Object, default: null }
})
</script>

<template>
  <section class="panel p-5">
    <div class="mb-4 flex items-center justify-between">
      <h3 class="font-semibold text-slate-950">Root Cause Analysis</h3>
      <RiskBadge v-if="investigation" :value="investigation.risk_level" />
    </div>
    <p v-if="!investigation" class="text-sm text-slate-500">
      Run an investigation to see the evidence-backed root cause.
    </p>
    <div v-else class="space-y-4">
      <p class="text-sm leading-6 text-slate-700">{{ investigation.root_cause_summary }}</p>
      <ConfidenceMeter :value="investigation.confidence_score" />
    </div>
  </section>
</template>

