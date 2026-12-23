import { StrictMode } from 'react';
import { createRoot } from 'react-dom/client';
import { Analytics } from '@vercel/analytics/react';
import { App } from './App';
import '@fontsource/yellowtail/latin-400.css';
import '@fontsource-variable/big-shoulders';
import '@fontsource/barlow-condensed/latin-400.css';
import '@fontsource/barlow-condensed/latin-500.css';
import '@fontsource/barlow-condensed/latin-600.css';
import '@fontsource/barlow-condensed/latin-700.css';
import './styles/app.css';

createRoot(document.getElementById('root')!).render(
  <StrictMode>
    <App />
    {/* Visitor counts in Vercel → Analytics. Query strings are dropped so checkout IDs are never sent. */}
    {import.meta.env.VITE_VERCEL_ANALYTICS && <Analytics beforeSend={(event) => ({ ...event, url: event.url.split('?')[0] })} />}
  </StrictMode>,
);
