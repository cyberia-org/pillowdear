/** @type {import('tailwindcss').Config} */
module.exports = {
  content: ["./index.html", "./partials/**/*.html"],
  theme: {
    extend: {
      colors: {
        void: "#0d0b1a",
        dream: "#181430",
        peach: "#fca5a5",
        coral: "#fb923c",
        periwinkle: "#818cf8",
        sky: "#7dd3fc",
        starlight: "#fde68a",
      },
      fontFamily: {
        display: ["system-ui", "-apple-system", "BlinkMacSystemFont", "Segoe UI", "sans-serif"],
        mono: ["ui-monospace", "SFMono-Regular", "Menlo", "Monaco", "Consolas", "monospace"],
      },
    },
  },
  plugins: [],
};
