export type Progress = {
  unlocked: number;
  stars: Record<string, number>;
  best: Record<string, number>;
  gold: number;
};

const MAX_LEVEL = 5000;
const WEEK_MS = 7 * 864e5;

const int = (v: unknown, min: number, max: number) =>
  Math.min(max, Math.max(min, Math.floor(Number(v)) || 0));

const record = (v: unknown, max: number, extraKey?: string) => {
  const out: Record<string, number> = {};
  if (v && typeof v === "object")
    for (const [k, n] of Object.entries(v)) {
      const level = Number(k);
      if (k === extraKey || (Number.isInteger(level) && level > 0 && level <= MAX_LEVEL)) out[k] = int(n, 0, max);
    }
  return out;
};

/** İstemciden gelen kaydı bilinen alanlara ve makul sınırlara indirger. */
export function cleanProgress(raw: unknown): Progress {
  const p = (raw && typeof raw === "object" ? raw : {}) as Partial<Progress>;
  return {
    unlocked: int(p.unlocked, 1, MAX_LEVEL + 1),
    stars: record(p.stars, 3),
    best: record(p.best, 1e9, "timeatk"),
    gold: int(p.gold, 0, 1e9),
  };
}

const maxEach = (a: Record<string, number>, b: Record<string, number>) => {
  const out = { ...a };
  for (const [k, n] of Object.entries(b)) out[k] = Math.max(out[k] ?? 0, n);
  return out;
};

/** Eski bir cihazdan gelen kayıt, bulutta kazanılmış yıldızları silemez. */
export function mergeProgress(stored: Progress, next: Progress): Progress {
  return {
    unlocked: Math.max(stored.unlocked, next.unlocked),
    stars: maxEach(stored.stars, next.stars),
    best: maxEach(stored.best, next.best),
    gold: next.gold,
  };
}

export const starSum = (stars: Record<string, number>) => Object.values(stars).reduce((a, b) => a + b, 0);

/** Hafta numarası; Pazartesi 00:00 UTC'de değişir (1970-01-05 Pazartesi). game.html weekSeed ile aynı. */
export const weekOf = (ts: number) => Math.floor((ts - 4 * 864e5) / WEEK_MS);
