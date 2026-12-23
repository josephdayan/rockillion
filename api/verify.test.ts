import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import handler from './verify';

const SID = 'cs_test_a1B2c3D4e5F6g7H8';

function call(stripeBody: unknown, stripeStatus = 200) {
  const fetchMock = vi.fn(async (_url: string, _init?: RequestInit) => new Response(JSON.stringify(stripeBody), { status: stripeStatus }));
  vi.stubGlobal('fetch', fetchMock);
  const out: { code?: number; body?: { ok: boolean; error?: string; token?: string } } = {};
  const res = {
    status(code: number) {
      out.code = code;
      return res;
    },
    setHeader() {},
    json(body: unknown) {
      out.body = body as typeof out.body;
    },
  };
  return handler({ method: 'GET', query: { session_id: SID } }, res).then(() => ({ ...out, fetchMock }));
}

describe('api/verify', () => {
  beforeEach(() => {
    process.env.STRIPE_SECRET_KEY = 'rk_test_x';
    process.env.UNLOCK_SIGNING_SECRET = 'secret';
    process.env.STRIPE_PAYMENT_LINK_ID = 'plink_1';
  });
  afterEach(() => vi.unstubAllGlobals());

  it('unlocks a paid session and pins the API version', async () => {
    const r = await call({ id: SID, status: 'complete', payment_status: 'paid', payment_link: 'plink_1' });
    expect(r.code).toBe(200);
    expect(r.body?.token?.startsWith(`${SID}.`)).toBe(true);
    const init = r.fetchMock.mock.calls[0][1]!;
    expect((init.headers as Record<string, string>)['Stripe-Version']).toMatch(/^\d{4}-\d{2}-\d{2}\./);
  });

  it('reports a delayed payment as pending, not failed', async () => {
    const r = await call({ id: SID, status: 'complete', payment_status: 'unpaid', payment_link: 'plink_1' });
    expect(r.code).toBe(202);
    expect(r.body?.error).toBe('pending');
  });

  it('rejects an abandoned session', async () => {
    const r = await call({ id: SID, status: 'expired', payment_status: 'unpaid', payment_link: 'plink_1' });
    expect(r.code).toBe(402);
  });

  it('rejects a paid session from another payment link', async () => {
    const r = await call({ id: SID, status: 'complete', payment_status: 'paid', payment_link: 'plink_other' });
    expect(r.code).toBe(402);
  });

  it('treats a Stripe outage as retryable', async () => {
    const r = await call({ error: {} }, 500);
    expect(r.code).toBe(502);
  });
});
