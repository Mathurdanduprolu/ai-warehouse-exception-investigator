<script setup>
import DatabaseAdminPanel from '../components/DatabaseAdminPanel.vue'

defineEmits(['seeded'])

const scenarios = [
  ['EXC-1001', 'Short pick due to empty forward bin'],
  ['EXC-1002', 'Packing mismatch with two units missing'],
  ['EXC-1003', 'Inventory blocked in pick bin'],
  ['EXC-1004', 'Wrong bin scan'],
  ['EXC-1005', 'License plate mismatch'],
  ['EXC-1006', 'Replenishment failed from blocked source bin'],
  ['EXC-1007', 'Hazmat storage rule violation'],
  ['EXC-1008', 'Expired lot pick attempt'],
  ['EXC-1009', 'VIP order at risk'],
  ['EXC-1010', 'Damaged inventory pick attempt']
]
</script>

<template>
  <div class="p-6 xl:p-8">
    <div class="mb-6">
      <p class="text-sm font-semibold uppercase text-cyan-700">Local demo operations</p>
      <h1 class="mt-1 text-3xl font-bold text-slate-950">Database Administration</h1>
    </div>

    <DatabaseAdminPanel @seeded="$emit('seeded')" />

    <section class="panel mt-6 p-6">
      <h2 class="mb-4 text-xl font-bold text-slate-950">Seeded Scenario List</h2>
      <div class="grid grid-cols-1 gap-3 md:grid-cols-2">
        <div v-for="[number, label] in scenarios" :key="number" class="rounded-lg border border-line p-4">
          <p class="text-sm font-bold text-slate-950">{{ number }}</p>
          <p class="mt-1 text-sm text-slate-600">{{ label }}</p>
        </div>
      </div>
    </section>
  </div>
</template>

