/** @type {import('tailwindcss').Config} */
export default {
  darkMode: "class",
  content: ["./index.html", "./src/**/*.{js,ts,jsx,tsx}"],
  theme: {
    extend: {
      colors: {
        ivory: {
          50: "#FCFAF6",
          100: "#F7F3EC",
          200: "#EFE9DD",
          300: "#E4DAC7",
        },
        forest: {
          50: "#EEF4F0",
          100: "#D5E3D9",
          200: "#AEC7B6",
          500: "#2D5F46",
          600: "#234C37",
          700: "#1B3B2B",
          800: "#142B20",
          900: "#0D1E16",
        },
        charcoal: {
          50: "#F3F4F3",
          100: "#DFE2DF",
          400: "#6B726D",
          600: "#3E4540",
          700: "#2B312D",
          800: "#1F2420",
          900: "#151916",
          950: "#0E110F",
        },
        sage: {
          100: "#E6ECE8",
          200: "#CDD8D0",
          300: "#A8B8AC",
          400: "#7A9183",
          500: "#5C7365",
        },
        beige: {
          100: "#F2EBE0",
          200: "#E4D8C5",
          300: "#D8CCB8",
          400: "#C4B39A",
          500: "#A69275",
        },
        copper: {
          100: "#F8ECE4",
          200: "#EED0BC",
          300: "#DFAC8A",
          400: "#CE8457",
          500: "#B86F43",
          600: "#995731",
          700: "#7A4324",
        },
      },
      fontFamily: {
        display: ['"Fraunces"', "Georgia", "serif"],
        sans: ['"Plus Jakarta Sans"', "system-ui", "sans-serif"],
        mono: ['"JetBrains Mono"', "ui-monospace", "monospace"],
      },
      animation: {
        "slow-zoom": "slowZoom 26s ease-in-out infinite alternate",
        "spin-slow": "spin 48s linear infinite",
        "float-soft": "floatSoft 7s ease-in-out infinite",
      },
      keyframes: {
        slowZoom: {
          "0%": { transform: "scale(1.0)" },
          "100%": { transform: "scale(1.08)" },
        },
        floatSoft: {
          "0%, 100%": { transform: "translateY(0px)" },
          "50%": { transform: "translateY(-10px)" },
        },
      },
    },
  },
  plugins: [],
};
