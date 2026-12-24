import { defineConfig, loadEnv, type Plugin } from 'vite';
import react from '@vitejs/plugin-react';

/** Writes /ads.txt for AdSense when VITE_ADSENSE_CLIENT is set; builds without it ship none. */
function adsTxt(client: string): Plugin {
  const pub = /^ca-(pub-\d{10,20})$/.exec(client)?.[1];
  return {
    name: 'ads-txt',
    apply: 'build',
    generateBundle() {
      if (!pub) return;
      this.emitFile({
        type: 'asset',
        fileName: 'ads.txt',
        source: `google.com, ${pub}, DIRECT, f08c47fec0942fa0\n`,
      });
    },
  };
}

export default defineConfig(({ mode }) => {
  const env = loadEnv(mode, process.cwd(), 'VITE_');
  return {
    // relative paths, so the build works from any folder
    base: './',
    plugins: [react(), adsTxt(env.VITE_ADSENSE_CLIENT ?? '')],
    // Visitor counts are on in every Vercel build and off elsewhere, where the counting script does not exist.
    define: {
      'import.meta.env.VITE_VERCEL_ANALYTICS': JSON.stringify(env.VITE_VERCEL_ANALYTICS || (process.env.VERCEL ? '1' : '')),
    },
    build: { target: 'es2022' },
    test: { environment: 'node', include: ['src/**/*.test.ts', 'api/**/*.test.ts'] },
  };
});
