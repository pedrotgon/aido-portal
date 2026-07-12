import path from 'path';
import { defineConfig, loadEnv } from 'vite';
import react from '@vitejs/plugin-react';

export default defineConfig(({ mode }) => {
  const env = loadEnv(mode, '.', '');
  const backendUrl = env.AIDO_BACKEND_URL || 'http://localhost:8000';
  return {
    server: {
      port: 3000,
      host: '0.0.0.0',
      allowedHosts: ['.loca.lt', '.trycloudflare.com', 'localhost', '127.0.0.1'],
      proxy: {
        '/chat': backendUrl,
        '/upload': backendUrl,
        '/health': backendUrl,
        '/system': backendUrl,
        '/pipeline': backendUrl,
        '/manual': backendUrl,
        '/events': backendUrl,
        '/convert': backendUrl,
        '/auth': backendUrl,
        '/data': backendUrl,
      }
    },
    plugins: [react()],
    define: {
      'process.env.API_KEY': JSON.stringify(env.GEMINI_API_KEY),
      'process.env.GEMINI_API_KEY': JSON.stringify(env.GEMINI_API_KEY)
    },
    resolve: {
      alias: {
        '@': path.resolve(__dirname, '.'),
      }
    }
  };
});
