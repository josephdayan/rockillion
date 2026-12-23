/**
 * GET /api/verify?session_id=cs_…
 *
 * Called when a buyer lands back on the site from the Stripe Payment Link.
 * Asks Stripe whether that Checkout Session was actually paid and, if so,
 * returns a signed unlock token for the browser to keep.
 *
 *   200 { ok: true, token }        paid: unlock
 *   202 { ok: false, 'pending' }   checkout finished but the money has not cleared yet
 *                                  (delayed methods such as Boleto); the browser asks again later
 *   402 { ok: false, 'not_paid' }  abandoned, failed, or a session from a different link
 *
 * Environment (set in Vercel → Project → Settings → Environment Variables, marked Sensitive):
 *   STRIPE_SECRET_KEY        rk_live_… / rk_test_… — a restricted key with only
 *                            Checkout Sessions: Read. (An sk_ key also works; avoid it.) (required)
 *   STRIPE_PAYMENT_LINK_ID   plink_… — only accept this link's sales (recommended)
 *   UNLOCK_SIGNING_SECRET    any long random string                 (required)
 */
import { createHmac } from 'node:crypto';

/** Pinned so a change to the account's default API version cannot change these responses. */
const STRIPE_VERSION = '2026-11-18.endive';

interface Req {
  method?: string;
  query: Record<string, string | string[] | undefined>;
}
interface Res {
  status: (code: number) => Res;
  setHeader: (name: string, value: string) => void;
  json: (body: unknown) => void;
}

export default async function handler(req: Req, res: Res): Promise<void> {
  res.setHeader('Cache-Control', 'no-store');
  if (req.method && req.method !== 'GET') {
    res.status(405).json({ ok: false, error: 'method_not_allowed' });
    return;
  }

  const key = process.env.STRIPE_SECRET_KEY;
  const signing = process.env.UNLOCK_SIGNING_SECRET;
  if (!key || !signing) {
    res.status(501).json({ ok: false, error: 'payments_not_configured' });
    return;
  }

  const raw = req.query.session_id;
  const sessionId = Array.isArray(raw) ? raw[0] : raw;
  if (!sessionId || !/^cs_(test|live)_[A-Za-z0-9]{10,200}$/.test(sessionId)) {
    res.status(400).json({ ok: false, error: 'bad_session_id' });
    return;
  }

  let session: { id?: string; payment_status?: string; status?: string; payment_link?: string | null };
  try {
    const r = await fetch(`https://api.stripe.com/v1/checkout/sessions/${sessionId}`, {
      headers: { Authorization: `Bearer ${key}`, 'Stripe-Version': STRIPE_VERSION },
    });
    if (r.status === 404) {
      res.status(404).json({ ok: false, error: 'unknown_session' });
      return;
    }
    if (!r.ok) throw new Error(`stripe ${r.status}`);
    session = (await r.json()) as typeof session;
  } catch {
    res.status(502).json({ ok: false, error: 'stripe_unreachable' });
    return;
  }

  const expectedLink = process.env.STRIPE_PAYMENT_LINK_ID;
  if (expectedLink && session.payment_link !== expectedLink) {
    res.status(402).json({ ok: false, error: 'not_paid' });
    return;
  }
  if (session.status === 'complete' && session.payment_status === 'unpaid') {
    res.status(202).json({ ok: false, error: 'pending' });
    return;
  }
  const paid = session.status === 'complete' && (session.payment_status === 'paid' || session.payment_status === 'no_payment_required');
  if (!paid) {
    res.status(402).json({ ok: false, error: 'not_paid' });
    return;
  }

  const signature = createHmac('sha256', signing).update(session.id!).digest('hex');
  res.status(200).json({ ok: true, token: `${session.id}.${signature}` });
}
