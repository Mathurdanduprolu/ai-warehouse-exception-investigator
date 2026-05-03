<script setup>
import { computed, ref } from 'vue'
import RiskBadge from './RiskBadge.vue'

const props = defineProps({
  exceptions: { type: Array, default: () => [] },
  selected: { type: String, default: '' }
})

defineEmits(['select'])

const severity = ref('ALL')
const type = ref('ALL')
const status = ref('ALL')

const filtered = computed(() =>
  props.exceptions.filter((item) => {
    return (
      (severity.value === 'ALL' || item.severity === severity.value) &&
      (type.value === 'ALL' || item.exception_type === type.value) &&
      (status.value === 'ALL' || item.status === status.value)
    )
  })
)

const types = computed(() => ['ALL', ...new Set(props.exceptions.map((item) => item.exception_type))])
const statuses = computed(() => ['ALL', ...new Set(props.exceptions.map((item) => item.status))])
</script>

<template>
  <section class="panel overflow-hidden">
    <div class="border-b border-line p-4">
      <h2 class="font-semibold text-slate-950">Exception Queue</h2>
      <div class="mt-4 grid grid-cols-1 gap-2">
        <select v-model="severity" class="rounded-md border border-line bg-white px-3 py-2 text-sm">
          <option v-for="item in ['ALL', 'LOW', 'MEDIUM', 'HIGH', 'CRITICAL']" :key="item">{{ item }}</option>
        </select>
        <select v-model="type" class="rounded-md border border-line bg-white px-3 py-2 text-sm">
          <option v-for="item in types" :key="item">{{ item }}</option>
        </select>
        <select v-model="status" class="rounded-md border border-line bg-white px-3 py-2 text-sm">
          <option v-for="item in statuses" :key="item">{{ item }}</option>
        </select>
      </div>
    </div>
    <div class="max-h-[680px] overflow-auto">
      <button
        v-for="item in filtered"
        :key="item.exception_number"
        class="w-full border-b border-line p-4 text-left transition hover:bg-slate-50"
        :class="selected === item.exception_number ? 'bg-cyan-50' : 'bg-white'"
        @click="$emit('select', item.exception_number)"
      >
        <div class="mb-2 flex items-center justify-between gap-2">
          <span class="font-semibold text-slate-950">{{ item.exception_number }}</span>
          <RiskBadge :value="item.severity" />
        </div>
        <p class="text-sm font-medium text-slate-700">{{ item.exception_type.replaceAll('_', ' ') }}</p>
        <p class="mt-1 line-clamp-2 text-xs text-slate-500">{{ item.description }}</p>
      </button>
      <div v-if="filtered.length === 0" class="p-6 text-sm text-slate-500">
        No exceptions match the selected filters.
      </div>
    </div>
  </section>
</template>

