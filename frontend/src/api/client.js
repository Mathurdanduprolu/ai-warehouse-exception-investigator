import axios from 'axios'

const api = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000',
  timeout: 60000
})

export async function fetchHealth() {
  const { data } = await api.get('/api/health')
  return data
}

export async function fetchExceptions() {
  const { data } = await api.get('/api/exceptions')
  return data
}

export async function fetchException(exceptionNumber) {
  const { data } = await api.get(`/api/exceptions/${exceptionNumber}`)
  return data
}

export async function runInvestigation(exceptionNumber) {
  const { data } = await api.post('/api/investigations/run', {
    exception_number: exceptionNumber
  })
  return data
}

export async function fetchInvestigationByException(exceptionNumber) {
  const { data } = await api.get(`/api/investigations/by-exception/${exceptionNumber}`)
  return data
}

export async function fetchKpis() {
  const { data } = await api.get('/api/kpis/summary')
  return data
}

export async function resetAndSeed() {
  const { data } = await api.post('/api/admin/reset-and-seed')
  return data
}

export default api

