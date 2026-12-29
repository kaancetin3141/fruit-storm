import { expect, test } from "bun:test";
import { askWaitMs, eventGoals, eventTier, LIFE_ASK_COOLDOWN_MS } from "./clan-event";

test("hedefler üye sayısıyla artar, küçük klan 3 kişi sayılır", () => {
  expect(eventGoals(1)).toEqual([18, 45, 90]);
  expect(eventGoals(3)).toEqual(eventGoals(1));
  expect(eventGoals(10)).toEqual([60, 150, 300]);
});
test("kademe tam hedefte açılır", () => {
  expect([17, 18, 45, 89, 500].map((s) => eventTier(s, 2))).toEqual([0, 1, 2, 2, 3]);
});
test("yeni can isteği bekleme süresi dolunca açılır", () => {
  expect(askWaitMs(null, 1000)).toBe(0);
  expect(askWaitMs(1000, 1000)).toBe(LIFE_ASK_COOLDOWN_MS);
  expect(askWaitMs(1000, 1000 + LIFE_ASK_COOLDOWN_MS)).toBe(0);
});
