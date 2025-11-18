// Rename this file to vite.config.mjs to ensure ESM compatibility.
import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

export default defineConfig({
  plugins: [react()],
})
