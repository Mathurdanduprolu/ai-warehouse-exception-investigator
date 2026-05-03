<script setup>
import { computed, ref, watch } from 'vue'
import ActionPlanStepper from '../components/ActionPlanStepper.vue'
import ExceptionDetail from '../components/ExceptionDetail.vue'
import ExceptionQueue from '../components/ExceptionQueue.vue'
import InvestigationPanel from '../components/InvestigationPanel.vue'
import RecommendationCard from '../components/RecommendationCard.vue'
import RootCauseCard from '../components/RootCauseCard.vue'
import { fetchInvestigationByException, runInvestigation } from '../api/client'

const props = defineProps({
  exceptions: { type: Array, default: () => [] },
  selectedExceptionNumber: { type: String, default: 'EXC-1001' }
})

defineEmits(['refresh'])

const selected = ref(props.selectedExceptionNumber)
const investigation = ref(null)
const running = ref(false)
const error = ref('')

const selectedException = computed(() =>
  props.exceptions.find((item) => item.exception_number === selected.value) || props.exceptions[0] || null
)

async function loadPrevious() {
  investigation.value = null
  error.value = ''
  if (!selected.value) return
  try {
    investigation.value = await fetchInvestigationByException(selected.value)
  } catch (err) {
    if (err.response?.status !== 404) {
      error.value = err.response?.data?.detail || err.message
    }
  }
}

async function runSelectedInvestigation() {
  running.value = true
  error.value = ''
  try {
    investigation.value = await runInvestigation(selected.value)
  } catch (err) {
    error.value = err.response?.data?.detail || err.message || 'Investigation failed'
  } finally {
    running.value = false
  }
}

watch(
  () => props.selectedExceptionNumber,
  (value) => {
    selected.value = value
  }
)

watch(selected, loadPrevious, { immediate: true })
</script>

<template>
  <div class="p-6 xl:p-8">
    <div class="mb-6">
      <p class="text-sm font-semibold uppercase text-cyan-700">Agent investigation workspace</p>
      <h1 class="mt-1 text-3xl font-bold text-slate-950">Evidence-Backed Exception Resolution</h1>
    </div>

    <p v-if="error" class="mb-5 rounded-lg border border-red-200 bg-red-50 p-4 text-sm text-red-700">{{ error }}</p>

    <div class="grid grid-cols-1 gap-5 xl:grid-cols-[330px_minmax(0,1fr)_420px]">
      <ExceptionQueue :exceptions="exceptions" :selected="selected" @select="selected = $event" />
      <div class="space-y-5">
        <ExceptionDetail :exception="selectedException" :running="running" @run="runSelectedInvestigation" />
        <RootCauseCard :investigation="investigation" />
        <RecommendationCard :investigation="investigation" />
        <ActionPlanStepper :actions="investigation?.recommended_actions || []" />
      </div>
      <InvestigationPanel :investigation="investigation" :running="running" />
    </div>
  </div>
</template>

