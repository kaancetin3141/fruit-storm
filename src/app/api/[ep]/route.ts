import { NextResponse } from "next/server";
import crypto from "crypto";
import type { Prisma } from "@prisma/client";
import { db } from "@/lib/db";
import { cleanProgress, creditableStars, mergeProgress, starSum, weekOf, type Progress } from "@/lib/progress";
import {
  askWaitMs, EVENT_MIN_STARS, eventGoals, eventTier, LIFE_ASK_MAX, LIFE_ASK_TTL_MS,
} from "@/lib/clan-event";
import { checkRateLimit, clientIp } from "@/lib/rate-limit";

/* Fruit Storm! — bulut backend (cloud save + liderlik + klan)
   Oyun client'ı POST {base}/{ep} çağırır; ep = register|login|guest|save|load|scores|clan|ping
   Yanıt sözleşmeleri game.html içindeki Api.mock ile birebir uyumludur. */

const hashPass = (pass: string) => {
  const salt = crypto.randomBytes(12).toString("hex");
  const h = crypto.scryptSync(pass, salt, 32).toString("hex");
  return salt + ":" + h;
};
const verifyPass = (pass: string, stored: string | null) => {
  if (!stored || !stored.includes(":")) return false;
  const [salt, h] = stored.split(":");
  const c = crypto.scryptSync(pass, salt, 32).toString("hex");
  return crypto.timingSafeEqual(Buffer.from(h, "hex"), Buffer.from(c, "hex"));
};
const tok = () => "tk_" + crypto.randomBytes(12).toString("hex");

const parseProgress = (raw: string | null | undefined): Progress | null => {
  if (!raw || raw === "{}") return null;
  try {
    return cleanProgress(JSON.parse(raw));
  } catch {
    return null;
  }
};

const CLAN_MAX = 30;
const AVATARS = 6;
const avatarOf = (v: unknown) => Math.min(AVATARS - 1, Math.max(0, Math.floor(Number(v)) || 0));
// Adlar başka oyuncuların ekranında gösterilir: HTML'e karışabilecek karakterleri at.
const cleanName = (v: unknown) => String(v || "").replace(/[<>&"'`]/g, "").trim().slice(0, 18);

/** Oyuncuyu klanından çıkarır; klan boş kalırsa silinir, kurucu ayrılırsa klan başka üyeye geçer. */
async function leaveClan(tx: Prisma.TransactionClient, playerId: string, clanId: string) {
  await tx.player.update({ where: { id: playerId }, data: { clanId: null } });
  const clan = await tx.clan.findUnique({ where: { id: clanId }, include: { players: { take: 1 } } });
  if (!clan) return;
  if (clan.players.length === 0) {
    await tx.clanChat.deleteMany({ where: { clanId } });
    await tx.clan.delete({ where: { id: clanId } });
  } else if (clan.ownerId === playerId) {
    await tx.clan.update({ where: { id: clanId }, data: { ownerId: clan.players[0].id } });
  }
}

async function playerFromToken(token: unknown) {
  if (typeof token !== "string" || !token) return null;
  const ses = await db.session.findUnique({
    where: { token },
    include: { player: true },
  });
  return ses ? ses.player : null;
}

const publicUser = (p: { email: string | null; name: string; avatar: number }) => ({
  email: p.email,
  name: p.name,
  avatar: p.avatar,
});

type WeekPlayer = { weekKey: number; weekStars: number };
const starsThisWeek = (p: WeekPlayer, week: number) => (p.weekKey === week ? p.weekStars : 0);
const clanStars = (players: WeekPlayer[], week: number) => players.reduce((a, p) => a + starsThisWeek(p, week), 0);

/** Can istekleri + haftalık etkinlik. Yeni tablolar henüz kurulmadıysa null döner, klan yine çalışır. */
async function clanExtras(clanId: string, meId: string, players: (WeekPlayer & { id: string })[]) {
  try {
    const now = Date.now(), week = weekOf(now);
    const [asks, mine, claim] = await Promise.all([
      db.lifeRequest.findMany({
        where: { clanId, playerId: { not: meId }, createdAt: { gt: new Date(now - LIFE_ASK_TTL_MS) }, player: { clanId } },
        orderBy: { createdAt: "asc" },
        include: { player: { select: { name: true, avatar: true } }, gifts: { select: { playerId: true } } },
      }),
      db.lifeRequest.findUnique({ where: { playerId: meId }, include: { _count: { select: { gifts: true } } } }),
      db.clanEventClaim.findUnique({ where: { playerId_week: { playerId: meId, week } } }),
    ]);
    const me = players.find((p) => p.id === meId);
    return {
      asks: asks
        .filter((a) => a.gifts.length < LIFE_ASK_MAX && !a.gifts.some((g) => g.playerId === meId))
        .map((a) => ({ id: a.playerId, name: a.player.name, av: a.player.avatar, got: a.gifts.length, max: LIFE_ASK_MAX })),
      life: {
        got: mine ? mine._count.gifts : 0,
        ready: mine ? mine._count.gifts - mine.taken : 0,
        max: LIFE_ASK_MAX,
        waitMs: askWaitMs(mine ? mine.createdAt.getTime() : null, now),
      },
      event: {
        stars: clanStars(players, week),
        goals: eventGoals(players.length),
        mine: me ? starsThisWeek(me, week) : 0,
        need: EVENT_MIN_STARS,
        claimed: claim ? claim.tier : 0,
      },
    };
  } catch (e) {
    console.error("clanExtras", e);
    return null;
  }
}

const clanPayload = async (clanId: string, meId: string) => {
  const clan = await db.clan.findUnique({
    where: { id: clanId },
    include: { players: true, chat: { orderBy: { ts: "desc" }, take: 30 } },
  });
  if (!clan) return null;
  return {
    name: clan.name,
    members: clan.players
      .map((m) => ({
        name: m.name,
        stars: m.totalStars,
        av: m.avatar,
        you: m.id === meId,
      }))
      .sort((a, b) => b.stars - a.stars),
    chat: clan.chat
      .reverse()
      .map((c) => ({ n: c.n, m: c.m, ts: c.ts.getTime() })),
    ...(await clanExtras(clanId, meId, clan.players)),
  };
};

export async function POST(
  req: Request,
  ctx: { params: Promise<{ ep: string }> }
) {
  const { ep } = await ctx.params;
  let b: Record<string, unknown> = {};
  try {
    b = await req.json();
  } catch {
    /* gövde opsiyonel */
  }

  try {
    /* ---------- PING ---------- */
    if (ep === "ping") return NextResponse.json({ ok: true });

    if (
      (ep === "register" || ep === "login" || ep === "guest") &&
      !checkRateLimit(`${ep}:${clientIp(req)}`, 20, 10 * 60_000).allowed
    )
      return NextResponse.json({ ok: false, error: "tooMany" });

    /* ---------- KAYIT ---------- */
    if (ep === "register") {
      const email = String(b.email || "").toLowerCase().trim();
      const pass = String(b.pass || "");
      const name = cleanName(b.name) || "Oyuncu";
      const avatar = avatarOf(b.avatar);
      if (!/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(email))
        return NextResponse.json({ ok: false, error: "badMail" });
      if (pass.length < 8)
        return NextResponse.json({ ok: false, error: "shortPass" });
      const exists = await db.player.findUnique({ where: { email } });
      if (exists) return NextResponse.json({ ok: false, error: "exists" });
      const progress: Progress = { unlocked: 1, stars: {}, best: {}, gold: 0 };
      const p = await db.player.create({
        data: {
          email,
          passHash: hashPass(pass),
          name,
          avatar,
          progress: JSON.stringify(progress),
          totalStars: 0,
        },
      });
      const token = tok();
      await db.session.create({ data: { token, playerId: p.id } });
      return NextResponse.json({
        ok: true,
        token,
        user: publicUser(p),
        progress,
      });
    }

    /* ---------- GİRİŞ ---------- */
    if (ep === "login") {
      const email = String(b.email || "").toLowerCase().trim();
      const pass = String(b.pass || "");
      const p = await db.player.findUnique({ where: { email } });
      if (!p || !p.passHash)
        return NextResponse.json({ ok: false, error: "noUser" });
      if (!verifyPass(pass, p.passHash))
        return NextResponse.json({ ok: false, error: "wrongPass" });
      const token = tok();
      await db.session.create({ data: { token, playerId: p.id } });
      return NextResponse.json({
        ok: true,
        token,
        user: publicUser(p),
        progress: parseProgress(p.progress),
      });
    }

    /* ---------- MİSAFİR ---------- */
    if (ep === "guest") {
      const name = cleanName(b.name) || "Oyuncu";
      const avatar = avatarOf(b.avatar);
      const p = await db.player.create({
        data: { name, avatar, progress: "{}", totalStars: 0 },
      });
      const token = tok();
      await db.session.create({ data: { token, playerId: p.id } });
      // Mock sözleşmesi: misafirde progress null — yerel kayıt korunur, kazançlar buluta yazılır
      return NextResponse.json({
        ok: true,
        token,
        user: { email: null, name, avatar },
        progress: null,
      });
    }

    /* ---------- KAYDET ---------- */
    if (ep === "save") {
      const p = await playerFromToken(b.token);
      if (!p) return NextResponse.json({ ok: false, error: "auth" });
      const stored = parseProgress(p.progress);
      const incoming = cleanProgress(b.progress);
      // "İlerlemeyi sıfırla" bilerek üzerine yazar, diğer kayıtlar birleştirilir.
      const pr = stored && b.reset !== true ? mergeProgress(stored, incoming) : incoming;
      const total = starSum(pr.stars);
      const before = stored ? starSum(stored.stars) : 0;
      // İlk kayıt cihazdaki eski yıldızları da getirir; onlar bu haftanın kazancı değil.
      const now = Date.now();
      const gain = creditableStars(before === 0 ? Math.min(3, total) : total - before, now - p.gainAt.getTime());
      const week = weekOf(now);
      await db.player.update({
        // gainAt koşulu: aynı anda gelen iki kayıt aynı süreyi iki kez kullanamaz
        where: { id: p.id, gainAt: p.gainAt },
        data: {
          progress: JSON.stringify(pr),
          totalStars: total,
          weekKey: week,
          ...(gain > 0 && { gainAt: new Date(now) }),
          weekStars: p.weekKey === week ? { increment: gain } : gain,
        },
      });
      return NextResponse.json({ ok: true });
    }

    /* ---------- YÜKLE ---------- */
    if (ep === "load") {
      const p = await playerFromToken(b.token);
      if (!p) return NextResponse.json({ ok: true, progress: null });
      return NextResponse.json({
        ok: true,
        progress: parseProgress(p.progress),
      });
    }

    /* ---------- LİDERLİK TABLOSU ---------- */
    if (ep === "scores") {
      const p = await playerFromToken(b.token);
      if (!p) return NextResponse.json({ ok: true, list: [] });
      const week = weekOf(Date.now());
      await db.player.update({
        where: { id: p.id },
        data: { name: cleanName(b.name) || p.name, avatar: avatarOf(b.avatar) },
      });
      // Bu haftanın kazançları; oyuncunun kendisi her zaman listede.
      const mine = p.weekKey === week ? p.weekStars : 0;
      const [top, ahead] = await Promise.all([
        db.player.findMany({
          where: { id: { not: p.id }, weekKey: week, weekStars: { gt: 0 } },
          orderBy: { weekStars: "desc" },
          take: 50,
          include: { clan: true },
        }),
        db.player.count({ where: { id: { not: p.id }, weekKey: week, weekStars: { gt: mine } } }),
      ]);
      return NextResponse.json({
        ok: true,
        me: { stars: mine, rank: ahead + 1 },
        list: top.map((t) => ({
          name: t.name,
          stars: t.weekStars,
          av: t.avatar,
          clan: t.clan ? t.clan.name : undefined,
        })),
      });
    }

    /* ---------- ÇIKIŞ ---------- */
    if (ep === "logout") {
      if (typeof b.token === "string" && b.token) await db.session.deleteMany({ where: { token: b.token } });
      return NextResponse.json({ ok: true });
    }

    /* ---------- HESABI SİL ---------- */
    if (ep === "delete") {
      const p = await playerFromToken(b.token);
      if (!p) return NextResponse.json({ ok: false, error: "auth" });
      await db.$transaction(async (tx) => {
        await tx.clanChat.deleteMany({ where: { playerId: p.id } });
        if (p.clanId) await leaveClan(tx, p.id, p.clanId);
        await tx.session.deleteMany({ where: { playerId: p.id } });
        await tx.player.delete({ where: { id: p.id } });
      });
      return NextResponse.json({ ok: true });
    }

    /* ---------- KLAN ---------- */
    if (ep === "clan") {
      const p = await playerFromToken(b.token);
      if (!p) return NextResponse.json({ ok: false, error: "auth" });
      const action = String(b.action || "");

      if (action === "create") {
        if (p.clanId) return NextResponse.json({ ok: false, error: "inClan" });
        const name = cleanName(b.name);
        if (name.length < 2)
          return NextResponse.json({ ok: false, error: "needField" });
        const taken = await db.clan.findUnique({ where: { name } });
        if (taken) return NextResponse.json({ ok: false, error: "clanTaken" });
        const clan = await db.clan.create({
          data: { name, ownerId: p.id },
        });
        await db.player.update({
          where: { id: p.id },
          data: { clanId: clan.id },
        });
        await db.clanChat.create({
          data: {
            clanId: clan.id,
            playerId: p.id,
            n: "Sistem",
            m: "Klan kuruldu! Hoş geldin " + p.name + "!",
          },
        });
        const payload = await clanPayload(clan.id, p.id);
        return NextResponse.json({ ok: true, clan: payload });
      }

      if (action === "list") {
        const clans = await db.clan.findMany({
          orderBy: { players: { _count: "desc" } },
          take: 10,
          include: { _count: { select: { players: true } } },
        });
        return NextResponse.json({
          ok: true,
          clans: clans.map((c) => ({ id: c.id, name: c.name, members: c._count.players, full: c._count.players >= CLAN_MAX })),
        });
      }

      if (action === "join") {
        if (p.clanId) return NextResponse.json({ ok: false, error: "inClan" });
        const clan = await db.clan.findUnique({
          where: { id: String(b.id || "") },
          include: { _count: { select: { players: true } } },
        });
        if (!clan) return NextResponse.json({ ok: false, error: "clanGone" });
        if (clan._count.players >= CLAN_MAX) return NextResponse.json({ ok: false, error: "clanFull" });
        await db.player.update({ where: { id: p.id }, data: { clanId: clan.id } });
        await db.clanChat.create({
          data: { clanId: clan.id, playerId: p.id, n: "Sistem", m: p.name + " klana katıldı!" },
        });
        return NextResponse.json({ ok: true, clan: await clanPayload(clan.id, p.id) });
      }

      if (action === "leave") {
        if (!p.clanId) return NextResponse.json({ ok: true });
        const clanId = p.clanId;
        await db.$transaction((tx) => leaveClan(tx, p.id, clanId));
        return NextResponse.json({ ok: true });
      }

      if (action === "chat") {
        if (!p.clanId)
          return NextResponse.json({ ok: false, error: "noClan" });
        const msg = String(b.msg || "").trim().slice(0, 140);
        if (msg)
          await db.clanChat.create({
            data: { clanId: p.clanId, playerId: p.id, n: p.name, m: msg },
          });
        const payload = await clanPayload(p.clanId, p.id);
        return NextResponse.json({ ok: true, clan: payload });
      }

      /* klandan can iste: oyuncu başına tek istek, 4 saatte bir yenilenir */
      if (action === "askLife") {
        const clanId = p.clanId;
        if (!clanId) return NextResponse.json({ ok: false, error: "noClan" });
        const ok = await db.$transaction(async (tx) => {
          // aynı anda gelen iki istek sıraya girsin
          await tx.$queryRaw`SELECT "id" FROM "Player" WHERE "id" = ${p.id} FOR UPDATE`;
          const old = await tx.lifeRequest.findUnique({
            where: { playerId: p.id },
            include: { _count: { select: { gifts: true } } },
          });
          // teslim alınmamış can varken istek yenilenmez, yoksa o canlar silinirdi
          if (old && (askWaitMs(old.createdAt.getTime(), Date.now()) > 0 || old._count.gifts > old.taken)) return false;
          if (old) await tx.lifeRequest.delete({ where: { playerId: p.id } });
          await tx.lifeRequest.create({ data: { playerId: p.id, clanId } });
          return true;
        });
        if (!ok) return NextResponse.json({ ok: false, error: "askWait" });
        return NextResponse.json({ ok: true, clan: await clanPayload(clanId, p.id) });
      }

      /* klan arkadaşına can gönder: bir isteğe bir kez */
      if (action === "giveLife") {
        const clanId = p.clanId, to = String(b.id || "");
        if (!clanId) return NextResponse.json({ ok: false, error: "noClan" });
        const given = await db.$transaction(async (tx) => {
          await tx.$queryRaw`SELECT "playerId" FROM "LifeRequest" WHERE "playerId" = ${to} FOR UPDATE`;
          const ask = await tx.lifeRequest.findFirst({
            where: { playerId: to, clanId, createdAt: { gt: new Date(Date.now() - LIFE_ASK_TTL_MS) }, player: { clanId } },
            include: { gifts: { select: { playerId: true } } },
          });
          if (!ask || to === p.id || ask.gifts.length >= LIFE_ASK_MAX || ask.gifts.some((g) => g.playerId === p.id)) return false;
          await tx.lifeGift.create({ data: { requestId: to, playerId: p.id } });
          return true;
        });
        return NextResponse.json({ ok: true, given, clan: await clanPayload(clanId, p.id) });
      }

      /* gelen canları teslim al. max: cihazda boş olan can sayısı; sığmayanlar sunucuda bekler */
      if (action === "takeLife") {
        const mine = await db.lifeRequest.findUnique({
          where: { playerId: p.id },
          include: { _count: { select: { gifts: true } } },
        });
        const room = Math.min(LIFE_ASK_MAX, Math.max(0, Math.floor(Number(b.max)) || 0));
        const n = mine ? Math.min(room, mine._count.gifts - mine.taken) : 0;
        if (!mine || n <= 0) return NextResponse.json({ ok: true, lives: 0 });
        // taken koşulu: iki cihaz aynı canı iki kez alamaz
        const done = await db.lifeRequest.updateMany({
          where: { playerId: p.id, createdAt: mine.createdAt, taken: mine.taken },
          data: { taken: mine.taken + n },
        });
        return NextResponse.json({ ok: true, lives: done.count ? n : 0 });
      }

      /* haftalık klan etkinliğinin açılan ödülleri */
      if (action === "claimEvent") {
        const clanId = p.clanId;
        if (!clanId) return NextResponse.json({ ok: false, error: "noClan" });
        const week = weekOf(Date.now());
        if (starsThisWeek(p, week) < EVENT_MIN_STARS) return NextResponse.json({ ok: false, error: "evNeed" });
        const players = await db.player.findMany({ where: { clanId }, select: { weekKey: true, weekStars: true } });
        const tier = eventTier(clanStars(players, week), players.length);
        const key = { playerId_week: { playerId: p.id, week } };
        const from = await db.$transaction(async (tx) => {
          await tx.$queryRaw`SELECT "id" FROM "Player" WHERE "id" = ${p.id} FOR UPDATE`;
          const old = (await tx.clanEventClaim.findUnique({ where: key }))?.tier ?? 0;
          if (tier > old) await tx.clanEventClaim.upsert({ where: key, create: { playerId: p.id, week, tier }, update: { tier } });
          return old;
        });
        return NextResponse.json({ ok: true, from, to: Math.max(from, tier), clan: await clanPayload(clanId, p.id) });
      }

      if (action === "info") {
        if (!p.clanId) return NextResponse.json({ ok: true, clan: null });
        const payload = await clanPayload(p.clanId, p.id);
        return NextResponse.json({ ok: true, clan: payload });
      }

      return NextResponse.json({ ok: false, error: "srvFail" });
    }

    return NextResponse.json({ ok: false, error: "srvFail" });
  } catch (e) {
    console.error("api/" + ep, e);
    return NextResponse.json({ ok: false, error: "srvFail" });
  }
}

export async function GET() {
  return NextResponse.json({ ok: true, srv: "fruit-storm" });
}
