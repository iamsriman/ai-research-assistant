/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{js,jsx}'],
  theme: {
    extend: {
      colors: {
        ink: '#17202a',
        mist: '#f6f8fb',
        line: '#dce3ea',
        pine: '#17615a',
        coral: '#d96c4f',
        amber: '#d79b31',
        violet: '#6e5aa8',
      },
      boxShadow: {
        soft: '0 16px 40px rgba(23, 32, 42, 0.08)',
      },
    },
  },
  plugins: [],
};
