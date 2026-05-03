<script setup>
import ExceptionQueue from '../components/ExceptionQueue.vue'
import ExceptionTypeChart from '../components/charts/ExceptionTypeChart.vue'
import KpiCards from '../components/KpiCards.vue'
import ResolutionTimeChart from '../components/charts/ResolutionTimeChart.vue'
import RootCauseChart from '../components/charts/RootCauseChart.vue'
import SeverityChart from '../components/SeverityChart.vue'

defineProps({
  exceptions: { type: Array, default: () => [] },
  kpis: { type: Object, default: null }
})

defineEmits(['open-investigation'])
</script>

<template>
  <div class="p-6 xl:p-8">
    <div class="mb-6 flex flex-wrap items-end justify-between gap-4">
      <div>
        <p class="text-sm font-semibold uppercase text-cyan-700">Warehouse control tower</p>
        <h1 class="mt-1 text-3xl font-bold text-slate-950">Exception Resolution Dashboard</h1>
      </div>
      <button
        class="rounded-lg bg-slate-950 px-4 py-2.5 text-sm font-semibold text-white hover:bg-slate-800"
        @click="$emit('open-investigation', exceptions[0]?.exception_number || 'EXC-1001')"
      >
        Open Investigation
      </button>
    </div>

    <KpiCards :kpis="kpis" />

    <div class="mt-6 grid grid-cols-1 gap-5 xl:grid-cols-3">
      <section class="panel p-5 xl:col-span-2">
        <div class="mb-4 flex items-center justify-between">
          <h2 class="font-semibold text-slate-950">Exceptions by Type</h2>
          <span class="text-xs font-semibold text-slate-500">Live queue mix</span>
        </div>
        <ExceptionTypeChart :data="kpis?.exceptions_by_type || []" />
      </section>
      <section class="panel p-5">
        <h2 class="mb-4 font-semibold text-slate-950">Severity Mix</h2>
        <SeverityChart :data="kpis?.exceptions_by_severity || []" />
      </section>
      <section class="panel p-5">
        <h2 class="mb-4 font-semibold text-slate-950">Resolution Trend</h2>
        <ResolutionTimeChart :data="kpis?.resolution_time_mock || []" />
      </section>
      <section class="panel p-5 xl:col-span-2">
        <h2 class="mb-4 font-semibold text-slate-950">Root Cause Pattern</h2>
        <RootCauseChart :data="kpis?.root_causes || []" />
      </section>
    </div>

    <div class="mt-6 grid grid-cols-1 gap-5 xl:grid-cols-3">
      <div class="xl:col-span-2">
        <ExceptionQueue
          :exceptions="exceptions.slice(0, 10)"
          :selected="exceptions[0]?.exception_number"
          @select="$emit('open-investigation', $event)"
        />
      </div>
      <section class="panel p-5">
        <h2 class="mb-4 font-semibold text-slate-950">Demo Focus</h2>
        <div class="space-y-3 text-sm leading-6 text-slate-600">
          <p>Each investigation shows classifier, inventory, task, rule, root cause, resolution, and supervisor-summary agents.</p>
          <p>Mock mode is deterministic and uses seeded database evidence, so the demo works without API cost.</p>
          <p>Live mode uses CrewAI with the same operational evidence and safe database tools.</p>
        </div>
      </section>
    </div>
  </div>
</template>

