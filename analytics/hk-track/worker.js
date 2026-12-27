/* HK tracker — food popup funnel analytics (popup assigned / shown / Call Now clicked)
   Events stored as KV keys: ev|<date>|<time>|<event>|<variant>|<device>|<source>|<page>|<rand>
   GET /track?e=popup_shown&v=peacock-charge&d=iphone&s=fb&p=soups.html
   GET /stats?k=<key>&days=7
*/
const STATS_KEY = 'hk-stats-7k2';
const TTL = 60 * 60 * 24 * 90; // 90 days

const CORS = {
  'Access-Control-Allow-Origin': '*',
  'Access-Control-Allow-Methods': 'GET,POST,OPTIONS',
  'Access-Control-Allow-Headers': 'Content-Type',
  'Cache-Control': 'no-store'
};
const EVENTS = ['assign', 'popup_shown', 'call_click', 'lead_submit', 'sms_click'];

function clean(s, max, re) {
  s = String(s || '').toLowerCase().slice(0, max);
  return re.test(s) ? s : '-';
}

function json(obj, status = 200) {
  return new Response(JSON.stringify(obj), { status, headers: { 'Content-Type': 'application/json', ...CORS } });
}

async function track(url) {
  const q = url.searchParams;
  const e = clean(q.get('e'), 20, /^[a-z_]{2,20}$/);
  if (!EVENTS.includes(e)) return json({ ok: false, err: 'bad event' }, 400);
  const v = clean(q.get('v'), 28, /^[a-z0-9-]{1,28}$/);
  const d = clean(q.get('d'), 12, /^[a-z]{2,12}$/);
  const s = clean(q.get('s'), 16, /^[a-z0-9_-]{1,16}$/);
  const p = clean(q.get('p'), 48, /^[a-z0-9._\/-]{1,48}$/);
  const l = clean(q.get('l') || '-', 24, /^[a-z0-9 .'\-]{1,24}$/);
  const now = new Date();
  const iso = now.toISOString();
  const day = iso.slice(0, 10);
  const hms = iso.slice(11, 19).replace(/:/g, '');
  const rand = Math.random().toString(36).slice(2, 6);
  const key = ['ev', day, hms, e, v, d, s, p, l, rand].join('|');
  await KV.put(key, '1', { expirationTtl: TTL });
  return json({ ok: true });
}

async function stats(url) {
  if (url.searchParams.get('k') !== STATS_KEY) return json({ ok: false, err: 'forbidden' }, 403);
  const hoursRaw = parseFloat(url.searchParams.get('hours') || '');
  const useHours = isFinite(hoursRaw) && hoursRaw > 0;
  const yday = url.searchParams.get('range') === 'yesterday' || url.searchParams.get('yday') === '1';
  const days = Math.min(60, Math.max(1, parseInt(url.searchParams.get('days') || '7', 10)));
  const nowMs = Date.now();
  const ydayStr = new Date(nowMs - 86400000).toISOString().slice(0, 10);
  const cutoff = useHours ? nowMs - hoursRaw * 3600000 : 0;
  const start = yday ? ydayStr : (useHours ? new Date(cutoff).toISOString() : new Date(nowMs - (days - 1) * 86400000).toISOString().slice(0, 10));
  const out = { days, hours: useHours ? hoursRaw : undefined, range: yday ? 'yesterday' : undefined, since: start, total: 0, byDay: {}, byEvent: {}, variants: {}, devices: {}, sources: {}, pages: {}, locations: {}, calls: { total: 0, byVariant: {}, byDevice: {}, byPage: {}, byLocation: {}, byCombo: {} }, sms: { total: 0, byVariant: {} }, shown: { total: 0, byVariant: {}, byDevice: {}, byLocation: {} } };
  let cursor;
  let scanned = 0;
  do {
    const r = await KV.list({ prefix: 'ev|', cursor, limit: 1000 });
    for (const k of r.keys) {
      const parts = k.name.split('|');
      // ev|date|time|event|variant|device|source|page|rand
      if (parts.length < 9) continue;
      const [, day, tm, e, v, d, s, p] = parts;
      const loc = parts.length >= 10 ? parts[8] : '-';
      if (yday) { if (day !== ydayStr) continue; }
      else if (useHours) {
        const ts = Date.parse(day + 'T' + tm.slice(0, 2) + ':' + tm.slice(2, 4) + ':' + tm.slice(4, 6) + 'Z');
        if (!(ts >= cutoff)) continue;
      } else if (day < start) continue;
      scanned++;
      out.total++;
      out.byDay[day] = out.byDay[day] || {};
      out.byDay[day][e] = (out.byDay[day][e] || 0) + 1;
      out.byEvent[e] = (out.byEvent[e] || 0) + 1;
      if (e === 'assign' || e === 'popup_shown') {
        out.variants[v] = (out.variants[v] || 0) + 1;
      }
      if (e === 'popup_shown') {
        out.shown.total++;
        out.shown.byVariant[v] = (out.shown.byVariant[v] || 0) + 1;
        out.shown.byDevice[d] = (out.shown.byDevice[d] || 0) + 1;
        out.shown.byLocation[loc] = (out.shown.byLocation[loc] || 0) + 1;
      }
      if (e === 'call_click' || e === 'lead_submit') {
        out.calls.total++;
        out.calls.byVariant[v] = (out.calls.byVariant[v] || 0) + 1;
        out.calls.byDevice[d] = (out.calls.byDevice[d] || 0) + 1;
        out.calls.byPage[p] = (out.calls.byPage[p] || 0) + 1;
        out.calls.byLocation[loc] = (out.calls.byLocation[loc] || 0) + 1;
        var combo = v + '  ·  ' + (loc === '-' ? 'unknown' : loc);
        out.calls.byCombo[combo] = (out.calls.byCombo[combo] || 0) + 1;
      }
      if (e === 'sms_click') { out.sms.total++; out.sms.byVariant[v] = (out.sms.byVariant[v] || 0) + 1; }
      out.devices[d] = (out.devices[d] || 0) + 1;
      out.sources[s] = (out.sources[s] || 0) + 1;
      out.pages[p] = (out.pages[p] || 0) + 1;
      out.locations[loc] = (out.locations[loc] || 0) + 1;
    }
    cursor = r.list_complete ? undefined : r.cursor;
    if (scanned > 20000) break;
  } while (cursor);
  return json({ ok: true, ...out });
}

addEventListener('fetch', event => {
  const req = event.request;
  if (req.method === 'OPTIONS') return event.respondWith(new Response(null, { status: 204, headers: CORS }));
  const url = new URL(req.url);
  if (url.pathname === '/track') return event.respondWith(track(url));
  if (url.pathname === '/stats') return event.respondWith(stats(url));
  return event.respondWith(json({ ok: true, service: 'hk-track' }));
});
