<script setup>
import AgentLogCard from './AgentLogCard.vue'
import AgentTimeline from './AgentTimeline.vue'
import EvidencePanel from './EvidencePanel.vue'

defineProps({
  investigation: { type: Object, default: null },
  running: { type: Boolean, default: false }
})
</script>

<template>
  <div class="space-y-5">
    <AgentTimeline :logs="investigation?.agent_logs || []" :running="running" />
    <EvidencePanel :logs="investigation?.agent_logs || []" />
    <section class="panel p-5">
      <h3 class="mb-4 font-semibold text-slate-950">Agent Logs</h3>
      <div v-if="!investigation" class="text-sm text-slate-500">Run an investigation to see agent-by-agent output.</div>
      <div v-else class="space-y-3">
        <AgentLogCard v-for="log in investigation.agent_logs" :key="`${log.agent_name}-${log.started_at}`" :log="log" />
      </div>
    </section>
  </div>
</template>

