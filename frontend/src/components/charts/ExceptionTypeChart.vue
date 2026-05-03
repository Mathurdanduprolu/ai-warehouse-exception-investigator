<script setup>
import { computed } from 'vue'
import { Bar } from 'vue-chartjs'
import { baseOptions } from './chartSetup'

const props = defineProps({
  data: { type: Array, default: () => [] }
})

const chartData = computed(() => ({
  labels: props.data.map((item) => item.label.replaceAll('_', ' ')),
  datasets: [
    {
      label: 'Exceptions',
      data: props.data.map((item) => item.value),
      backgroundColor: '#0891b2',
      borderRadius: 6
    }
  ]
}))
</script>

<template>
  <div class="h-72">
    <Bar :data="chartData" :options="baseOptions" />
  </div>
</template>

