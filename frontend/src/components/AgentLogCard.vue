<script setup>
import { computed, ref } from 'vue'
import ConfidenceMeter from './ConfidenceMeter.vue'

const props = defineProps({
  log: { type: Object, required: true }
})

const open = ref(false)
const evidenceText = computed(() => JSON.stringify(props.log.evidence_json, null, 2))
</script>

<template>
  <article class="rounded-lg border border-line bg-white p-4">
    <button class="flex w-full items-start justify-between gap-3 text-left" @click="open = !open">
      <div>
        <h4 class="font-semibold text-slate-950">{{ log.agent_name }}</h4>
        <p class="mt-1 text-xs text-slate-500">{{ log.agent_role }} · {{ log.duration_ms }}ms</p>
      </div>
      <span class="status-pill">{{ log.status }}</span>
    </button>
    <p class="mt-3 text-sm leading-6 text-slate-700">{{ log.output_summary }}</p>
    <div class="mt-3">
      <ConfidenceMeter :value="log.confidence_score" />
    </div>
    <pre v-if="open" class="mt-4 max-h-80 overflow-auto rounded-lg bg-slate-950 p-4 text-xs leading-5 text-slate-100">{{ evidenceText }}</pre>
  </article>
</template>

