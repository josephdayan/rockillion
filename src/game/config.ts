/** Day one. Change this one line to (re)launch; everything else follows from it. */
export const LAUNCH_DATE = '2026-12-19';
/** How many past days the archive offers. */
export const ARCHIVE_DAYS = 15;

export const QUESTIONS_PER_DAY = 7;
export const SECONDS_PER_QUESTION = 25;

export const ARCHIVE_PRICE = '$4.99';
/** Shown at the bottom of shared results. */
export const SHARE_URL = (import.meta.env?.VITE_SHARE_URL as string | undefined) ?? 'rockillion.app';
/**
 * Stripe Payment Link for the archive unlock (https://buy.stripe.com/…). Paste it here, or set
 * VITE_STRIPE_PAYMENT_LINK, which overrides it. Until there is one, the archive stays locked and
 * its button reads "Checkout opens soon".
 */
export const PAYMENT_LINK = (import.meta.env?.VITE_STRIPE_PAYMENT_LINK as string | undefined) || 'https://buy.stripe.com/dRm5kC6773ag0TifTWasg02';
