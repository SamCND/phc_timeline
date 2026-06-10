import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';

export default defineConfig({
  plugins: [react()],
  // For offline/exhibition builds served from a subfolder or file://
  base: './',
  build: {
    outDir: 'dist',
    // Single chunk for offline simplicity — split later if needed
    rollupOptions: {
      output: {
        manualChunks: undefined,
      },
    },
  },
});
