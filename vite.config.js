import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'
import tailwindcss from '@tailwindcss/vite'

// https://vitejs.dev/config/
export default defineConfig({
  plugins: [
    react(),
    tailwindcss(),
  ],
  server: {
    proxy: {
      // Proxy all /api/* calls to FastAPI backend during development
      '/voice': { target: 'http://localhost:8000', changeOrigin: true },
      '/chat':  { target: 'http://localhost:8000', changeOrigin: true },
      '/market':{ target: 'http://localhost:8000', changeOrigin: true },
      '/weather':{ target: 'http://localhost:8000', changeOrigin: true },
      '/schemes':{ target: 'http://localhost:8000', changeOrigin: true },
      '/health': { target: 'http://localhost:8000', changeOrigin: true },
    },
  },
})
