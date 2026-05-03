<script setup>
import { computed } from 'vue'
import { Line } from 'vue-chartjs'
import { baseOptions } from './chartSetup'

const props = defineProps({
  data: { type: Array, default: () => [] }
})

const chartData = computed(() => ({
  labels: props.data.map((item) => item.label),
  datasets: [
    {
      label: 'Avg minutes',
      data: props.data.map((item) => item.value),
      borderColor: '#4f46e5',
      backgroundColor: '#4f46e5',
      tension: 0.35
    }
  ]
}))
</script>

<template>
  <div class="h-72">
    <Line :data="chartData" :options="baseOptions" />
  </div>
</template>

