import { useEffect, useRef } from 'react';
import type { AdPlacement } from './adsense';
import { ADSENSE_CLIENT, AD_SLOTS, adsEnabled, loadAdSense } from './adsense';

/**
 * One responsive AdSense unit. Renders nothing when ads are off, when the placement has
 * no unit id, or when `hidden` is set (players who paid for the archive see no ads).
 * Development builds show a dashed placeholder instead, so the layout can be checked.
 */
export function AdSlot({ placement, hidden = false }: { placement: AdPlacement; hidden?: boolean }) {
  const slot = AD_SLOTS[placement];
  const ref = useRef<HTMLModElement>(null);
  const live = adsEnabled && slot !== '' && !hidden;

  useEffect(() => {
    if (!live || !ref.current) return;
    // StrictMode runs effects twice; AdSense throws if one <ins> is filled twice.
    if (ref.current.dataset.pushed) return;
    ref.current.dataset.pushed = '1';
    loadAdSense();
    try {
      (window.adsbygoogle = window.adsbygoogle || []).push({});
    } catch {
      // an ad that fails to load must never affect the game
    }
  }, [live]);

  if (hidden) return null;
  if (!live) {
    return import.meta.env.DEV ? (
      <aside className="ad ad--placeholder" aria-hidden="true">
        Ad · {placement}
      </aside>
    ) : null;
  }
  return (
    <aside className="ad" aria-label="Advertisement">
      <span className="ad__label">Advertisement</span>
      <ins
        ref={ref}
        className="adsbygoogle"
        style={{ display: 'block' }}
        data-ad-client={ADSENSE_CLIENT}
        data-ad-slot={slot}
        data-ad-format="auto"
        data-full-width-responsive="true"
      />
    </aside>
  );
}
