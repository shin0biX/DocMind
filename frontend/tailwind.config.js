export default {
  content: ['./index.html', './src/**/*.{ts,tsx}'],
  theme: {
    extend: {
      colors: {
        bone: '#EFEBE0',
        surface: '#FBF9F3',
        paper: '#FFFEFA',
        ink: '#111111',
        muted: '#55514A',
        evidence: '#F6E21A',
        action: '#2D3BFF',
      },
      fontFamily: {
        sans: ['"Space Grotesk"', 'system-ui', 'sans-serif'],
        mono: ['"JetBrains Mono"', 'ui-monospace', 'monospace'],
        serif: ['"Source Serif 4"', 'Georgia', 'serif'],
      },
      boxShadow: {
        hard: '3px 3px 0 #111',
        'hard-lg': '8px 8px 0 #111',
      },
      borderRadius: { DEFAULT: '0px' },
      borderWidth: { 3: '3px' },
      gridTemplateColumns: { 16: 'repeat(16, minmax(0, 1fr))', 8: 'repeat(8, minmax(0, 1fr))', 24: 'repeat(24, minmax(0, 1fr))' },
    },
  },
  plugins: [],
};