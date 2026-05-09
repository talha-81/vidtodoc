/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  darkMode: 'selector',
  theme: {
    extend: {
      colors: {
        erpai: {
          navy: '#0B1120', // Sidebar dark
          blue: '#1E40AF', // Primary buttons/accents
          light: '#F8FAFC', // Backgrounds
          muted: '#64748B', // Secondary text
        }
      },
      fontFamily: {
        sans: ['Inter', 'sans-serif'],
      }
    },
  },
  plugins: [],
}
