/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{vue,js}'],
  theme: {
    extend: {
      colors: {
        ink: '#111827',
        panel: '#f8fafc',
        line: '#e5e7eb'
      },
      boxShadow: {
        enterprise: '0 14px 40px rgba(15, 23, 42, 0.08)'
      }
    }
  },
  plugins: []
}

