<script setup>
import { AlertTriangle, CheckCircle2, Clock, ShieldCheck, Target, TrendingUp } from 'lucide-vue-next'

defineProps({
  kpis: { type: Object, default: null }
})

const cards = [
  { key: 'open_exceptions', label: 'Open Exceptions', icon: AlertTriangle, suffix: '' },
  { key: 'critical_exceptions', label: 'Critical Exceptions', icon: ShieldCheck, suffix: '' },
  { key: 'estimated_orders_at_risk', label: 'Orders at Risk', icon: Clock, suffix: '' },
  { key: 'avg_confidence_score', label: 'Average Confidence', icon: TrendingUp, suffix: '%' },
  { key: 'most_common_exception_type', label: 'Most Common Exception', icon: Target, suffix: '' },
  { key: 'pending_supervisor_approvals', label: 'Pending Approvals', icon: CheckCircle2, suffix: '' }
]
</script>

<template>
  <div class="grid grid-cols-1 gap-4 md:grid-cols-2 xl:grid-cols-6">
    <div v-for="card in cards" :key="card.key" class="metric-card">
      <div class="mb-4 flex items-center justify-between">
        <span class="text-xs font-semibold uppercase text-slate-500">{{ card.label }}</span>
        <component :is="card.icon" class="h-4 w-4 text-cyan-600" />
      </div>
      <p class="truncate text-2xl font-bold text-slate-950">
        <template v-if="card.key === 'avg_confidence_score'">
          {{ Math.round((kpis?.[card.key] || 0) * 100) }}{{ card.suffix }}
        </template>
        <template v-else>
          {{ kpis?.[card.key] ?? '-' }}{{ card.suffix }}
        </template>
      </p>
    </div>
  </div>
</template>

