/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{vue,ts}"],
  darkMode: "class",
  theme: {
    extend: {
      colors: {
        // Bleu électrique — identité premium
        brand: {
          50: "#edf4ff",
          100: "#dce9ff",
          200: "#c0d6fe",
          300: "#94bcfd",
          400: "#6196fa",
          500: "#3b82f6",
          600: "#2563eb",
          700: "#1d4ed8",
          800: "#1e40af",
          900: "#1e3a8a",
          950: "#172554",
        },
        // Teinte neutre bleutée pour les surfaces
        surface: {
          50: "#f6f9ff",
          100: "#ecf3fe",
          200: "#dbe7fb",
        },
      },
      boxShadow: {
        // Ombres douces teintées bleu
        soft: "0 1px 2px rgb(30 64 175 / 0.04), 0 8px 24px -8px rgb(37 99 235 / 0.12)",
        lift: "0 4px 8px rgb(30 64 175 / 0.06), 0 20px 44px -12px rgb(37 99 235 / 0.22)",
        glow: "0 4px 16px rgb(59 130 246 / 0.35)",
        inset: "inset 0 1px 2px rgb(30 64 175 / 0.06)",
      },
      borderRadius: {
        xl: "0.875rem",
        "2xl": "1.25rem",
        "3xl": "1.75rem",
      },
    },
  },
  plugins: [],
};
