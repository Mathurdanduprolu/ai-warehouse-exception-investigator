<script setup>
import { onMounted, ref } from 'vue'
import AppShell from './components/AppShell.vue'
import DashboardPage from './pages/DashboardPage.vue'
import InvestigationPage from './pages/InvestigationPage.vue'
import AdminPage from './pages/AdminPage.vue'
import { fetchExceptions, fetchHealth, fetchKpis } from './api/client'

const page = ref('dashboard')
const exceptions = ref([])
const kpis = ref(null)
const health = ref(null)
const loading = ref(true)
const error = ref('')
const selectedExceptionNumber = ref('EXC-1001')
const toast = ref('')

async function loadData() {
  loading.value = true
  error.value = ''
  try {
    const [healthData, exceptionData, kpiData] = await Promise.all([
      fetchHealth(),
      fetchExceptions(),
      fetchKpis()
    ])
    health.value = healthData
    exceptions.value = exceptionData
    kpis.value = kpiData
    if (!selectedExceptionNumber.value && exceptionData.length) {
      selectedExceptionNumber.value = exceptionData[0].exception_number
    }
  } catch (err) {
    error.value = err.response?.data?.detail || err.message || 'Unable to load demo data'
  } finally {
    loading.value = false
  }
}

function navigate(nextPage) {
  page.value = nextPage
}

function openInvestigation(exceptionNumber) {
  selectedExceptionNumber.value = exceptionNumber
  page.value = 'investigation'
}

function showToast(message) {
  toast.value = message
  window.setTimeout(() => {
    toast.value = ''
  }, 3200)
}

onMounted(loadData)
</script>

<template>
  <AppShell :active-page="page" :health="health" @navigate="navigate">
    <div v-if="toast" class="fixed right-6 top-6 z-50 rounded-lg bg-ink px-4 py-3 text-sm font-medium text-white shadow-enterprise">
      {{ toast }}
    </div>

    <div v-if="error" class="m-6 rounded-lg border border-red-200 bg-red-50 p-4 text-sm text-red-700">
      {{ error }}
    </div>

    <div v-else-if="loading" class="grid min-h-screen place-items-center text-slate-500">
      Loading warehouse operations data...
    </div>

    <DashboardPage
      v-else-if="page === 'dashboard'"
      :exceptions="exceptions"
      :kpis="kpis"
      @open-investigation="openInvestigation"
    />
    <InvestigationPage
      v-else-if="page === 'investigation'"
      :exceptions="exceptions"
      :selected-exception-number="selectedExceptionNumber"
      @refresh="loadData"
    />
    <AdminPage
      v-else
      @seeded="() => { showToast('Database reset and seeded successfully'); loadData(); }"
    />
  </AppShell>
</template>

