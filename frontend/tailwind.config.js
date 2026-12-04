export default {
  darkMode: 'class',
  content: ['./index.html', './src/**/*.{ts,tsx}'],
  theme: {
    extend: {
      colors: {
        canvas: 'rgb(var(--canvas) / <alpha-value>)',
        stage: 'rgb(var(--stage) / <alpha-value>)',
        surface: 'rgb(var(--surface) / <alpha-value>)',
        subtle: 'rgb(var(--surface-subtle) / <alpha-value>)',
        paper: 'rgb(var(--paper) / <alpha-value>)',
        ink: 'rgb(var(--ink) / <alpha-value>)',
        muted: 'rgb(var(--muted) / <alpha-value>)',
        edge: 'rgb(var(--edge) / <alpha-value>)',
        evidence: 'rgb(var(--evidence) / <alpha-value>)',
        'evidence-warm': 'rgb(var(--evidence-warm) / <alpha-value>)',
        'evidence-ink': 'rgb(var(--evidence-ink) / <alpha-value>)',
        action: 'rgb(var(--action) / <alpha-value>)',
      },
      fontFamily: {
        sans: ['Inter', 'system-ui', '-apple-system', 'sans-serif'],
        mono: ['"JetBrains Mono"', 'ui-monospace', 'monospace'],
        serif: ['"Source Serif 4"', 'Georgia', 'serif'],
      },
      boxShadow: {
        soft: 'var(--shadow-soft)',
        sheet: 'var(--shadow-sheet)',
      },
      gridTemplateColumns: {
        16: 'repeat(16, minmax(0, 1fr))',
        8: 'repeat(8, minmax(0, 1fr))',
        24: 'repeat(24, minmax(0, 1fr))',
      },
    },
  },
  plugins: [],
};