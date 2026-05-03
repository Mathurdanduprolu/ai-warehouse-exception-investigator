<script setup>
import { ref } from 'vue'
import { resetAndSeed } from '../api/client'

const emit = defineEmits(['seeded'])
const confirming = ref(false)
const running = ref(false)
const error = ref('')

async function resetDatabase() {
  running.value = true
  error.value = ''
  try {
    await resetAndSeed()
    confirming.value = false
    emit('seeded')
  } catch (err) {
    error.value = err.response?.data?.detail || err.message || 'Reset failed'
  } finally {
    running.value = false
  }
}
</script>

<template>
  <section class="panel p-6">
    <div class="flex flex-wrap items-start justify-between gap-4">
      <div>
        <h2 class="text-xl font-bold text-slate-950">Database Status</h2>
        <p class="mt-2 text-sm text-slate-600">
          The local SQLite database can be reset to the deterministic demo scenarios.
        </p>
      </div>
      <button class="rounded-lg bg-red-600 px-4 py-2.5 text-sm font-semibold text-white hover:bg-red-700" @click="confirming = true">
        Reset and Reseed
      </button>
    </div>
    <p v-if="error" class="mt-4 rounded-lg border border-red-200 bg-red-50 p-3 text-sm text-red-700">{{ error }}</p>

    <div v-if="confirming" class="fixed inset-0 z-40 grid place-items-center bg-slate-950/40 p-4">
      <div class="w-full max-w-md rounded-lg bg-white p-6 shadow-enterprise">
        <h3 class="text-lg font-bold text-slate-950">Reset local demo database?</h3>
        <p class="mt-2 text-sm leading-6 text-slate-600">
          This deletes current investigations and reloads the seeded warehouse scenarios.
        </p>
        <div class="mt-6 flex justify-end gap-3">
          <button class="rounded-lg border border-line px-4 py-2 text-sm font-semibold text-slate-700" @click="confirming = false">
            Cancel
          </button>
          <button class="rounded-lg bg-red-600 px-4 py-2 text-sm font-semibold text-white disabled:bg-slate-300" :disabled="running" @click="resetDatabase">
            {{ running ? 'Resetting...' : 'Confirm Reset' }}
          </button>
        </div>
      </div>
    </div>
  </section>
</template>

