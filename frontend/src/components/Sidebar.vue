<script setup>
import { Activity, Boxes, Database, LayoutDashboard } from 'lucide-vue-next'

defineProps({
  activePage: { type: String, required: true },
  health: { type: Object, default: null }
})

defineEmits(['navigate'])

const navItems = [
  { key: 'dashboard', label: 'Dashboard', icon: LayoutDashboard },
  { key: 'investigation', label: 'Investigations', icon: Activity },
  { key: 'admin', label: 'Database Admin', icon: Database }
]
</script>

<template>
  <aside class="sticky top-0 hidden h-screen w-72 flex-col bg-slate-950 text-white lg:flex">
    <div class="border-b border-white/10 p-6">
      <div class="flex items-center gap-3">
        <div class="grid h-11 w-11 place-items-center rounded-lg bg-cyan-500/20 text-cyan-200">
          <Boxes class="h-6 w-6" />
        </div>
        <div>
          <p class="text-sm font-semibold uppercase tracking-wide text-cyan-200">AI Warehouse</p>
          <h1 class="text-lg font-semibold leading-tight">Exception Investigator</h1>
        </div>
      </div>
    </div>

    <nav class="flex-1 space-y-2 p-4">
      <button
        v-for="item in navItems"
        :key="item.key"
        class="flex w-full items-center gap-3 rounded-lg px-4 py-3 text-left text-sm font-medium transition"
        :class="activePage === item.key ? 'bg-white text-slate-950' : 'text-slate-300 hover:bg-white/10 hover:text-white'"
        @click="$emit('navigate', item.key)"
      >
        <component :is="item.icon" class="h-4 w-4" />
        {{ item.label }}
      </button>
    </nav>

    <div class="border-t border-white/10 p-5 text-xs text-slate-300">
      <div class="mb-2 flex items-center justify-between">
        <span>Backend</span>
        <span class="rounded bg-emerald-400/15 px-2 py-1 text-emerald-200">{{ health?.status || 'unknown' }}</span>
      </div>
      <div class="flex items-center justify-between">
        <span>Agent mode</span>
        <span class="rounded bg-white/10 px-2 py-1">{{ health?.agent_execution_mode || 'mock' }}</span>
      </div>
    </div>
  </aside>
</template>

