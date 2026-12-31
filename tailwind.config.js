module.exports = {
  content: [
    "./newssite/templates/**/*.html",
    "./news/templates/**/*.html",
    "./home/templates/**/*.html",
    "./search/templates/**/*.html",
  ],
  theme: {
    extend: {
      fontFamily: {
        hindi: ['Noto Sans Devanagari', 'sans-serif'],
        english: ['Inter', 'sans-serif'],
      }
    },
  },
  plugins: [require('@tailwindcss/typography')],
}
