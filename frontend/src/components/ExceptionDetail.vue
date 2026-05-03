<script setup>
import RiskBadge from './RiskBadge.vue'

defineProps({
  exception: { type: Object, default: null },
  running: { type: Boolean, default: false }
})

defineEmits(['run'])
</script>

<template>
  <section class="panel p-5">
    <div v-if="!exception" class="text-sm text-slate-500">Select an exception to inspect details.</div>
    <div v-else>
      <div class="mb-5 flex flex-wrap items-start justify-between gap-3">
        <div>
          <p class="text-sm font-semibold uppercase text-slate-500">{{ exception.exception_type.replaceAll('_', ' ') }}</p>
          <h2 class="mt-1 text-2xl font-bold text-slate-950">{{ exception.exception_number }}</h2>
        </div>
        <div class="flex items-center gap-2">
          <RiskBadge :value="exception.severity" />
          <span class="status-pill">{{ exception.status }}</span>
        </div>
      </div>
      <p class="rounded-lg border border-line bg-slate-50 p-4 text-sm leading-6 text-slate-700">
        {{ exception.description }}
      </p>
      <dl class="mt-5 grid grid-cols-2 gap-4 text-sm xl:grid-cols-4">
        <div>
          <dt class="text-xs font-semibold uppercase text-slate-500">Order</dt>
          <dd class="mt-1 font-medium text-slate-950">{{ exception.order_number || 'None' }}</dd>
        </div>
        <div>
          <dt class="text-xs font-semibold uppercase text-slate-500">SKU</dt>
          <dd class="mt-1 font-medium text-slate-950">{{ exception.sku || 'None' }}</dd>
        </div>
        <div>
          <dt class="text-xs font-semibold uppercase text-slate-500">Bin</dt>
          <dd class="mt-1 font-medium text-slate-950">{{ exception.bin_code || 'None' }}</dd>
        </div>
        <div>
          <dt class="text-xs font-semibold uppercase text-slate-500">License Plate</dt>
          <dd class="mt-1 font-medium text-slate-950">{{ exception.license_plate || 'None' }}</dd>
        </div>
      </dl>
      <button
        class="mt-5 inline-flex items-center rounded-lg bg-cyan-600 px-4 py-2.5 text-sm font-semibold text-white shadow-sm transition hover:bg-cyan-700 disabled:cursor-not-allowed disabled:bg-slate-300"
        :disabled="running"
        @click="$emit('run')"
      >
        {{ running ? 'Running Investigation...' : 'Run Investigation' }}
      </button>
    </div>
  </section>
</template>

