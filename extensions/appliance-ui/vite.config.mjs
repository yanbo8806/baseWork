import { defineConfig } from 'vite'
export default defineConfig({ base: '/workspace/builder/', build: { chunkSizeWarningLimit: 3000 } })
