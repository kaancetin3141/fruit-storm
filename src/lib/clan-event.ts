/* Klan yardımlaşması ve haftalık klan etkinliği kuralları (veritabanından bağımsız) */

export const LIFE_ASK_MAX = 5; // bir istekle toplanabilecek can
export const LIFE_ASK_COOLDOWN_MS = 4 * 36e5;
export const LIFE_ASK_TTL_MS = 24 * 36e5; // bu süreden sonra isteğe can gönderilemez
export const EVENT_MIN_STARS = 3; // ödül almak için kişisel katkı

const TIER_PER_MEMBER = [6, 15, 30];

/** Hedefler klan büyüklüğüyle artar; çok küçük klan en az 3 kişi sayılır. */
export const eventGoals = (members: number) => TIER_PER_MEMBER.map((n) => n * Math.max(3, members));

export const eventTier = (stars: number, members: number) => eventGoals(members).filter((g) => stars >= g).length;

export const askWaitMs = (lastAsk: number | null, now: number) =>
  lastAsk === null ? 0 : Math.max(0, lastAsk + LIFE_ASK_COOLDOWN_MS - now);
