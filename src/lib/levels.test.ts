import { expect, test } from "bun:test";
import { readFileSync } from "fs";

// Oyun tek dosya: bölüm üreticisi oradan alınıp sınanır.
const html = readFileSync("public/game.html", "utf8");
const cut = (re: RegExp) => html.match(re)![0];
const getLevel = new Function(
  `const ROWS=8,COLS=8;${cut(/function mulberry32[\s\S]*?\n(?=\S)/)}${cut(/function getLevel\(n\)\{[\s\S]*?\n  return L;\}/)};return getLevel`,
)();

test("palamut bölümleri: sütunlar ayrı ve altları açık", () => {
  for (let n = 17; n <= 400; n += 8) {
    const L = getLevel(n);
    expect(L.mode).toBe("drop");
    expect(new Set(L.acorns).size).toBe(L.collect[0].need);
    for (const x of [...L.stones, ...L.chests, ...L.crates, ...L.locked]) expect(L.acorns).not.toContain(x[1]);
    expect(L.choco).toEqual([]);
  }
});

test("renkli kasa: meyvesi oyunda var, başka engelle çakışmaz", () => {
  let seen = 0;
  for (let n = 1; n <= 400; n++) {
    const L = getLevel(n);
    if (n < 22) expect(L.crates).toEqual([]);
    const other = new Set([...L.stones, ...L.chests, ...L.choco, ...L.locked].map((x: number[]) => x[0] * 8 + x[1]));
    for (const [r, c, want] of L.crates) {
      seen++;
      expect(other.has(r * 8 + c)).toBe(false);
      expect(want).toBeLessThan(L.kinds);
    }
  }
  expect(seen).toBeGreaterThan(100);
});
