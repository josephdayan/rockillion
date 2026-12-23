/** Day one. Change this one line to (re)launch; everything else follows from it. */
export const LAUNCH_DATE = '2026-12-19';
/** How many past days the archive offers. */
export const ARCHIVE_DAYS = 15;

export const QUESTIONS_PER_DAY = 7;
export const SECONDS_PER_QUESTION = 25;

export const ARCHIVE_PRICE = '$4.99';
/** Shown at the bottom of shared results; empty leaves the line out. */
export const SHARE_URL = (import.meta.env?.VITE_SHARE_URL as string | undefined) ?? '';
/** Stripe Payment Link for the archive. Until one is set, the archive is free for everyone. */
export const PAYMENT_LINK = (import.meta.env?.VITE_STRIPE_PAYMENT_LINK as string | undefined) ?? '';
