import {
  ArcElement,
  BarElement,
  CategoryScale,
  Chart as ChartJS,
  Legend,
  LinearScale,
  LineElement,
  PointElement,
  Tooltip
} from 'chart.js'

ChartJS.register(
  ArcElement,
  BarElement,
  CategoryScale,
  Legend,
  LinearScale,
  LineElement,
  PointElement,
  Tooltip
)

export const baseOptions = {
  responsive: true,
  maintainAspectRatio: false,
  plugins: {
    legend: {
      labels: {
        boxWidth: 10,
        color: '#475569'
      }
    }
  },
  scales: {
    y: {
      ticks: { color: '#64748b' },
      grid: { color: '#e5e7eb' }
    },
    x: {
      ticks: { color: '#64748b' },
      grid: { display: false }
    }
  }
}

