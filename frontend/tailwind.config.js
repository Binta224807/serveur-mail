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
          500: "#3b6fe0",
          600: "#2f5cc4",
          700: "#274aa0",
          900: "#16264f",
        },
      },
    },
  },
  plugins: [],
};
