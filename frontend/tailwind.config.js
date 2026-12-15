/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{vue,ts}"],
  darkMode: "class",
  theme: {
    extend: {
      colors: {
        brand: {
          50: "#eef4ff",
          100: "#dbe6fe",
          200: "#bfd3fe",
          300: "#93b4fd",
          400: "#608bfa",
          500: "#3b6fe0",
          600: "#2f5cc4",
          700: "#274aa0",
          800: "#233e84",
          900: "#16264f",
          950: "#0e1a3a",
        },
      },
    },
  },
  plugins: [],
};
