<script setup>
import { computed } from 'vue'
import { Doughnut } from 'vue-chartjs'
import './charts/chartSetup'

const props = defineProps({
  data: { type: Array, default: () => [] }
})

const chartData = computed(() => ({
  labels: props.data.map((item) => item.label),
  datasets: [
    {
      data: props.data.map((item) => item.value),
      backgroundColor: ['#16a34a', '#ca8a04', '#ea580c', '#dc2626'],
      borderWidth: 0
    }
  ]
}))

const options = {
  responsive: true,
  maintainAspectRatio: false,
  plugins: {
    legend: {
      position: 'bottom',
      labels: { boxWidth: 10, color: '#475569' }
    }
  }
}
</script>

<template>
  <div class="h-72">
    <Doughnut :data="chartData" :options="options" />
  </div>
</template>

