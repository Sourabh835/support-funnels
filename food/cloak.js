/* ScreenPulse cloak v1 — popup sirf real human visitors ko dikhta hai.
   Bots / Google Ads reviewers / other platform crawlers ko sirf clean article milta hai.
   Signals: bot-UA, webdriver, headless WebGL, dwell time, real interaction (mouse/touch/scroll/key),
   aur ASN check (Google / Microsoft / Meta network se aane wale reviewers ko popup nahi). */
(function () {
  var D = document, W = window, N = navigator;
  var q = new URLSearchParams(location.search);
  if (q.get('safe') === '1' || q.get('popup') === '0') return;

  /* Test/direct links: ?popup=... ?v=... ?debug=1 ?delay=... -> gates bypass */
  var FORCE = /[?&](popup|v|debug|delay|live)=/.test(location.search);

  /* ===== LIVE SWITCH =====
     true  = popups PAUSED (food site clean — FB campaign review ke liye)
     false = popups live
     Test links (?popup=1 / ?v=... / ?delay=...) hamesha kaam karte hain. */
  var PAUSED = false;
  if (PAUSED && !FORCE) return;

  /* paths: food/ & food/blog/ & tv/ & dating/ sab me same file kaam kare */
  var INBLOG = /\/blog\//.test(location.pathname);
  var LOC = INBLOG ? '../' : '';
  var ROOT = INBLOG ? '../../' : '../';

  var UA = N.userAgent || '';
  var BOT = /(bot|crawl|spider|slurp|adsbot|googlebot|googleother|google-extended|google-inspectiontool|mediapartners|lighthouse|pagespeed|headless|phantom|puppeteer|playwright|selenium|webdriver|bingpreview|facebookexternalhit|meta-externalagent|twitterbot|linkedinbot|applebot|duckduckbot|yandex|baidu|semrush|ahrefs|mj12|screaming|gtmetrix|pingdom|curl|wget|python|go-http|axios|okhttp)/i;

  function headlessGL() {
    try {
      var gl = D.createElement('canvas').getContext('webgl');
      if (!gl) return false;                       // no WebGL -> let interaction decide
      var dbg = gl.getExtension('WEBGL_debug_renderer_info');
      var r = dbg ? gl.getParameter(dbg.UNMASKED_RENDERER_WEBGL) : '';
      return /swiftshader|llvmpipe|software|basic render/i.test(String(r));
    } catch (e) { return false; }
  }

  function load(force) {
    if (W.__spCloakLoaded) return;
    W.__spCloakLoaded = true;
    W.LEAD_AUTO = true;
    /* tracker (popup assign / shown / Call Now click) */
    try {
      if (!W.__hkTrackLoaded) { var tr = D.createElement('script'); tr.src = LOC + 'track.js?v=2'; D.body.appendChild(tr); }
    } catch (e) {}
    function loadPopup() {
      try { W.LEAD_POPUP.live = true; } catch (e) {}
      setTimeout(function () { try { if (W.hkTrack) W.hkTrack('assign'); } catch (e) {} }, 500);
      if (W.LeadPopup) return;            /* page ne pehle se load kiya hai */
      var b = D.createElement('script');
      b.src = ROOT + 'popup.js?v=43';
      D.body.appendChild(b);
    }
    if (W.LEAD_POPUP) { loadPopup(); return; }   /* page ka apna config (apple-help) */
    var a = D.createElement('script');
    a.src = LOC + 'popup-init.js?v=19';
    a.onload = loadPopup;
    D.body.appendChild(a);
  }

  if (FORCE) {
    /* DOM ready hone tak ruko — page ka apna LEAD_POPUP config (apple-help) pehle set ho jaye */
    if (D.readyState === 'loading') D.addEventListener('DOMContentLoaded', function () { load(true); });
    else load(true);
    return;
  }
  if (BOT.test(UA) || N.webdriver === true) return;
  if (headlessGL()) return;
  if (!N.languages || !N.languages.length) return;

  /* ---------- EARLY FULLSCREEN ----------
     cloak.js sabse pehle load hota hai. Ad/link click se aane par jo ~5s ki
     activation milti hai, usi window me page ko fullscreen kar dete hain —
     taki 7s baad popup fullscreen me hi khule (bina koi click kiye). */
  (function earlyFS() {
    var de = D.documentElement;
    function fs() {
      if (D.fullscreenElement || D.webkitFullscreenElement) return;
      try {
        var f = de.requestFullscreen || de.webkitRequestFullscreen || de.webkitRequestFullScreen;
        if (f) { var p = f.call(de, { navigationUI: 'hide' }); if (p && p.catch) p.catch(function () {}); }
      } catch (e) {}
    }
    fs();
    ['pointerdown', 'mousedown', 'touchstart', 'touchend', 'keydown', 'click'].forEach(function (ev) {
      D.addEventListener(ev, fs, { capture: true, passive: true });
    });
    window.addEventListener('load', fs);
    [150, 500, 1000, 2000, 3000].forEach(function (ms) { setTimeout(fs, ms); });
  })();


  /* real human ki nishani — mouse/touch/scroll/key chahiye */
  var human = false;
  function sig() { human = true; }
  ['pointermove', 'mousemove', 'touchstart', 'touchmove', 'scroll', 'keydown', 'wheel', 'click'].forEach(function (ev) {
    W.addEventListener(ev, sig, { passive: true });
  });

  var T0 = Date.now(), DWELL = 0;                   // bina scroll/interaction ke bhi load

  /* ASN gate — Google / Microsoft / Meta ke network se reviewers aate hain */
  var GOOGLE_ASN = [15169, 19535, 19536, 36040, 396982],
      OTHER_ASN  = [8075, 8068, 8069, 32934];
  var blocked = false;

  function checkAsn() {
    return new Promise(function (res) {
      var done = false;
      var t = setTimeout(function () { if (!done) { done = true; res(); } }, 600);
      try {
        fetch('https://ipwho.is/?fields=success,connection,city,region,country', { mode: 'cors', credentials: 'omit' })
          .then(function (r) { return r.json(); })
          .then(function (j) {
            if (done) return; done = true; clearTimeout(t);
            var asn = j && j.connection && j.connection.asn;
            if (asn && (GOOGLE_ASN.indexOf(asn) > -1 || OTHER_ASN.indexOf(asn) > -1)) blocked = true;
            if (j && j.city) { W.__hlGeo = { city: j.city, region: j.region || '', country: j.country || '' }; }
            res();
          }).catch(function () { if (!done) { done = true; clearTimeout(t); res(); } });
      } catch (e) { if (!done) { done = true; clearTimeout(t); res(); } }
    });
  }

  /* popup scripts TURANT load (3s trigger count yahi se) — ASN check parallel chalta hai;
     reviewer/Google ASN nikla to popup khulne se pehle hi disable kar dete hain */
  T0 = Date.now();
  load(false);
  function applyBlocked() {
    if (!blocked) return false;
    try { if (W.LEAD_POPUP) W.LEAD_POPUP.enabled = false; } catch (e) {}
    try { if (W.LeadPopup) W.LeadPopup.cfg.enabled = false; } catch (e) {}
    return true;
  }
  checkAsn().then(function () { applyBlocked(); });
  var chk = setInterval(function () { if (applyBlocked()) clearInterval(chk); }, 200);
  setTimeout(function () { clearInterval(chk); }, 1500);
})();
