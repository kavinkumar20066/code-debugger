/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      // -----------------------------------------------------------------------
      // COLOR PALETTE — Premium dark IDE theme
      // Inspired by VSCode dark+ with a cyber-blue accent system
      // -----------------------------------------------------------------------
      colors: {
        // Base surfaces (darkest → lightest)
        ide: {
          900: '#0a0e1a',   // Deepest background (editor bg)
          850: '#0d1120',   // App background
          800: '#111827',   // Panel background
          750: '#161d30',   // Sidebar background
          700: '#1a2236',   // Card / elevated surface
          600: '#1e2a42',   // Hover states
          500: '#253350',   // Borders, dividers
          400: '#3d5280',   // Muted text, inactive tabs
          300: '#6b82a8',   // Secondary text
          200: '#94a8c8',   // Primary text
          100: '#c8d5e8',   // Headings
          50:  '#e8eef7',   // Bright text
        },
        // Accent — electric blue (primary interactive color)
        accent: {
          900: '#001233',
          800: '#00267a',
          700: '#0039c7',
          600: '#0050ff',
          500: '#3b82f6',   // Primary accent
          400: '#60a5fa',
          300: '#93c5fd',
          200: '#bfdbfe',
          100: '#dbeafe',
        },
        // Success green (for cache hits, successful runs)
        success: {
          900: '#052e16',
          500: '#22c55e',
          400: '#4ade80',
          300: '#86efac',
        },
        // Warning amber (for LLM calls, timeouts)
        warning: {
          900: '#1c1003',
          500: '#f59e0b',
          400: '#fbbf24',
          300: '#fcd34d',
        },
        // Error red (for code errors, failures)
        error: {
          900: '#1f0a0a',
          500: '#ef4444',
          400: '#f87171',
          300: '#fca5a5',
        },
        // Complexity colors
        complexity: {
          constant:  '#22c55e',   // O(1)
          linear:    '#3b82f6',   // O(N)
          nlogn:     '#f59e0b',   // O(N log N)
          quadratic: '#ef4444',   // O(N²)
          cubic:     '#dc2626',   // O(N³)
          exponential: '#7c2d12', // O(2^N)
        },
      },

      // -----------------------------------------------------------------------
      // TYPOGRAPHY
      // -----------------------------------------------------------------------
      fontFamily: {
        sans: ['Inter', 'system-ui', 'sans-serif'],
        mono: ['JetBrains Mono', 'Fira Code', 'Cascadia Code', 'monospace'],
      },
      fontSize: {
        'xxs': '0.65rem',
      },

      // -----------------------------------------------------------------------
      // ANIMATIONS
      // -----------------------------------------------------------------------
      keyframes: {
        // Pulsing glow for AI thinking state
        'glow-pulse': {
          '0%, 100%': { boxShadow: '0 0 8px 2px rgba(59, 130, 246, 0.3)' },
          '50%':       { boxShadow: '0 0 20px 6px rgba(59, 130, 246, 0.6)' },
        },
        // Slide up for the AI popup
        'slide-up': {
          '0%':   { transform: 'translateY(100%)', opacity: '0' },
          '100%': { transform: 'translateY(0)',    opacity: '1' },
        },
        // Fade in for overlays
        'fade-in': {
          '0%':   { opacity: '0' },
          '100%': { opacity: '1' },
        },
        // Typing dots for AI loading
        'bounce-dot': {
          '0%, 80%, 100%': { transform: 'scale(0)', opacity: '0.5' },
          '40%':            { transform: 'scale(1)', opacity: '1' },
        },
        // Shimmer loading effect
        'shimmer': {
          '0%':   { backgroundPosition: '-200% 0' },
          '100%': { backgroundPosition: '200% 0' },
        },
      },
      animation: {
        'glow-pulse':  'glow-pulse 2s ease-in-out infinite',
        'slide-up':    'slide-up 0.3s cubic-bezier(0.16, 1, 0.3, 1)',
        'fade-in':     'fade-in 0.2s ease-out',
        'bounce-dot':  'bounce-dot 1.4s ease-in-out infinite',
        'shimmer':     'shimmer 1.5s linear infinite',
      },

      // -----------------------------------------------------------------------
      // EFFECTS
      // -----------------------------------------------------------------------
      backdropBlur: {
        xs: '2px',
      },
      boxShadow: {
        'glow-blue':    '0 0 20px rgba(59, 130, 246, 0.4)',
        'glow-green':   '0 0 20px rgba(34, 197, 94, 0.4)',
        'glow-red':     '0 0 20px rgba(239, 68, 68, 0.4)',
        'panel':        '0 4px 24px rgba(0, 0, 0, 0.5)',
        'popup':        '0 8px 48px rgba(0, 0, 0, 0.7), 0 0 1px rgba(59, 130, 246, 0.3)',
      },
    },
  },
  plugins: [],
}
