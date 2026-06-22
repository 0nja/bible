/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{js,jsx}'],
  theme: {
    extend: {
      colors: {
        // "vert pétrole" scale — petrol green (#549b8c) with deep variants.
        petrol: {
          50: '#f2f8f7',
          100: '#d9ebe8',
          200: '#b3d7d1',
          300: '#86bcb3',
          400: '#549b8c',
          500: '#3f8576',
          600: '#2f6b60',
          700: '#28574f',
          800: '#1d4851',
          900: '#143339',
          950: '#0c2329',
        },
      },
      fontFamily: {
        serif: ['Georgia', 'Cambria', 'serif'],
      },
    },
  },
  plugins: [],
}
