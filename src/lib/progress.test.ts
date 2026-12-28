import { expect, test } from "bun:test";
import { cleanProgress, creditableStars, mergeProgress, starSum, weekOf } from "./progress";

test("bölüm başına en fazla 3 yıldız sayılır, geçersiz bölümler atılır", () => {
  const p = cleanProgress({ unlocked: 4, stars: { 1: 999, 2: -5, "0": 3, x: 3, "1.5": 3 }, gold: "abc" });
  expect(p.stars).toEqual({ "1": 3, "2": 0 });
  expect(p.gold).toBe(0);
  expect(cleanProgress(null)).toEqual({ unlocked: 1, stars: {}, best: {}, gold: 0 });
});
test("açılmamış bölümün yıldızı sayılmaz", () => {
  expect(cleanProgress({ unlocked: 2, stars: { 1: 3, 2: 3, 3: 3 } }).stars).toEqual({ "1": 3, "2": 3 });
});
test("sıralamaya geçen süreden fazla yıldız yazılamaz", () => {
  expect(creditableStars(3, 0)).toBe(3);
  expect(creditableStars(15000, 0)).toBe(3);
  expect(creditableStars(9, 60_000)).toBe(9);
  expect(creditableStars(15000, 7 * 864e5)).toBe(1083);
  expect(creditableStars(-4, 60_000)).toBe(0);
});
test("süreli mod rekoru korunur", () => {
  expect(cleanProgress({ best: { timeatk: 1200 } }).best).toEqual({ timeatk: 1200 });
});
test("eski cihazın kaydı yıldızları geri almaz", () => {
  const cloud = cleanProgress({ unlocked: 5, stars: { 1: 3, 2: 2 } });
  const merged = mergeProgress(cloud, cleanProgress({ unlocked: 4, stars: { 1: 1, 3: 1 } }));
  expect(merged.unlocked).toBe(5);
  expect(starSum(merged.stars)).toBe(6);
});
test("hafta Pazartesi değişir", () => {
  const sunday = Date.parse("2026-12-27T23:59:59Z");
  expect(weekOf(sunday + 1000)).toBe(weekOf(sunday) + 1);
  expect(weekOf(Date.parse("2026-12-21T00:00:00Z"))).toBe(weekOf(sunday));
});
