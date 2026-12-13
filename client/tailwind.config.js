/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{js,jsx}'],
  theme: {
    extend: {
      colors: {
        primary: {
          DEFAULT: '#174A72',
          dark: '#103650',
        },
        secondary: '#167C80',
        success: '#237A4B',
        warning: '#9A5B00',
        danger: '#B42318',
        page: '#F7F9FB',
        surface: '#FFFFFF',
        ink: '#17212B',
        muted: '#536271',
        borderline: '#D9E1E8',
      },
      fontFamily: {
        sans: ['"Noto Sans"', '"Noto Sans Kannada"', 'system-ui', 'sans-serif'],
      },
    },
  },
  plugins: [],
};
