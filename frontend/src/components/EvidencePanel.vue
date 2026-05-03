<script setup>
import { computed, ref } from 'vue'

const props = defineProps({
  logs: { type: Array, default: () => [] }
})

const openIndex = ref(0)
const groups = computed(() =>
  props.logs.map((log) => ({
    title: log.agent_name,
    subtitle: log.task_name,
    evidence: log.evidence_json
  }))
)
</script>

<template>
  <section class="panel p-5">
    <h3 class="mb-4 font-semibold text-slate-950">Evidence Used</h3>
    <div v-if="groups.length === 0" class="text-sm text-slate-500">
      Agent evidence appears here after an investigation.
    </div>
    <div v-else class="space-y-3">
      <div v-for="(group, index) in groups" :key="group.title" class="rounded-lg border border-line">
        <button class="flex w-full items-center justify-between p-3 text-left" @click="openIndex = openIndex === index ? -1 : index">
          <span>
            <span class="block text-sm font-semibold text-slate-950">{{ group.title }}</span>
            <span class="text-xs text-slate-500">{{ group.subtitle }}</span>
          </span>
          <span class="text-xs font-semibold text-cyan-700">{{ openIndex === index ? 'Hide' : 'View' }}</span>
        </button>
        <pre v-if="openIndex === index" class="max-h-72 overflow-auto border-t border-line bg-slate-50 p-3 text-xs leading-5 text-slate-700">{{ JSON.stringify(group.evidence, null, 2) }}</pre>
      </div>
    </div>
  </section>
</template>

