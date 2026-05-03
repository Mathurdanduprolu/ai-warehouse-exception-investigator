<script setup>
import { computed } from 'vue'
import { Bar } from 'vue-chartjs'
import { baseOptions } from './chartSetup'

const props = defineProps({
  data: { type: Array, default: () => [] }
})

const options = computed(() => ({
  ...baseOptions,
  indexAxis: 'y',
  plugins: { ...baseOptions.plugins, legend: { display: false } }
}))

const chartData = computed(() => ({
  labels: props.data.map((item) => item.label),
  datasets: [
    {
      label: 'Root causes',
      data: props.data.map((item) => item.value),
      backgroundColor: '#0f766e',
      borderRadius: 6
    }
  ]
}))
</script>

<template>
  <div class="h-72">
    <Bar :data="chartData" :options="options" />
  </div>
</template>

