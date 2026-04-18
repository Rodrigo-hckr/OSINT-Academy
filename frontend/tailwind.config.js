/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{ts,tsx}'],
  theme: {
    extend: {
      fontFamily: {
        mono: ['JetBrains Mono', 'monospace'],
        sans: ['Syne', 'sans-serif'],
      },
      colors: {
        accent: '#00ff88',
        'accent-dim': 'rgba(0,255,136,0.12)',
        bg: '#0b0c10',
        bg2: '#111318',
        bg3: '#1a1d24',
      },
    },
  },
  plugins: [],
}
