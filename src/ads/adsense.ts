/**
 * Google AdSense. Everything here is off until VITE_ADSENSE_CLIENT is set, so builds
 * without it ship no ad code at all and make no request to Google.
 */
const env = import.meta.env ?? {};

/** Publisher id, e.g. `ca-pub-1234567890123456`. */
export const ADSENSE_CLIENT = /^ca-pub-\d{10,20}$/.test(String(env.VITE_ADSENSE_CLIENT ?? ''))
  ? String(env.VITE_ADSENSE_CLIENT)
  : '';

/** Ad unit ids from AdSense → Ads → By ad unit. A placement without one shows nothing. */
export const AD_SLOTS = {
  home: String(env.VITE_ADSENSE_SLOT_HOME ?? ''),
  results: String(env.VITE_ADSENSE_SLOT_RESULTS ?? ''),
} as const;

export type AdPlacement = keyof typeof AD_SLOTS;

export const adsEnabled = ADSENSE_CLIENT !== '';

declare global {
  interface Window {
    adsbygoogle?: unknown[];
  }
}

let loading = false;

/** Adds Google's loader script once. Safe to call on every render. */
export function loadAdSense(): void {
  if (!adsEnabled || loading || typeof document === 'undefined') return;
  loading = true;
  const s = document.createElement('script');
  s.async = true;
  s.crossOrigin = 'anonymous';
  s.src = `https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=${ADSENSE_CLIENT}`;
  document.head.appendChild(s);
}
