/* HK funnel tracker — popup assign / shown / Call Now click events.
   Endpoint: Cloudflare Worker (KV). Works on iPhone Safari, Android, desktop, WeChat etc. */
(function () {
  var EP = 'https://hk-track.sp-edge-x7k2.workers.dev/track';
  if (window.__hkTrackLoaded) return;
  window.__hkTrackLoaded = true;

  function device() {
    var u = navigator.userAgent || '';
    if (/iPhone|iPad|iPod/i.test(u)) return 'iphone';
    if (/Android/i.test(u)) return 'android';
    if (/Macintosh|Mac OS X/i.test(u)) return 'mac';
    if (/Windows/i.test(u)) return 'windows';
    if (/Linux/i.test(u)) return 'linux';
    return 'other';
  }
  function source() {
    try {
      var q = new URLSearchParams(location.search);
      if (q.get('fbclid')) return 'fb';
      if (q.get('ttclid')) return 'tiktok';
      if (q.get('gclid') || q.get('gbraid') || q.get('wbraid')) return 'google';
      var u = (q.get('utm_source') || '').toLowerCase();
      if (u) return u.replace(/[^a-z0-9_-]/g, '').slice(0, 16) || 'utm';
      if (document.referrer) {
        try {
          var h = new URL(document.referrer).hostname.replace(/^www\./, '');
          if (/facebook\.com|fb\.com|m\.facebook/.test(h)) return 'fb';
          if (/instagram\.com/.test(h)) return 'ig';
          if (/google\./.test(h)) return 'google';
          if (/bing\.com/.test(h)) return 'bing';
        } catch (e) {}
      }
    } catch (e) {}
    return 'direct';
  }
  function pageName() {
    var p = (location.pathname || '/').replace(/^\/food\/?/, '');
    p = p.replace(/\/$/, '');
    if (!p || p === 'food') return 'home';
    if (p.length > 48) p = p.slice(0, 48);
    return p;
  }
  var seen = {};
  window.hkTrack = function (ev) {
    try {
      if (!ev) return;
      if (seen[ev] && ev !== 'call_click') return;       /* ek page par ek hi baar */
      seen[ev] = 1;
      var v = (window.LEAD_POPUP && window.LEAD_POPUP.name) || '-';
      var city = '';
      try { city = (window.__hlGeo && window.__hlGeo.city) || ''; } catch (e) {}
      city = String(city).toLowerCase().replace(/[^a-z0-9 .'\-]/g, '').slice(0, 24);
      var q = EP + '?e=' + encodeURIComponent(ev) +
        '&v=' + encodeURIComponent(String(v).toLowerCase().replace(/[^a-z0-9-]/g, '').slice(0, 28) || '-') +
        '&d=' + encodeURIComponent(device()) +
        '&s=' + encodeURIComponent(source()) +
        '&p=' + encodeURIComponent(pageName()) +
        '&l=' + encodeURIComponent(city || '-') +
        '&_=' + Math.random().toString(36).slice(2, 7);
      if (navigator.sendBeacon) {
        /* sendBeacon GET-style is not allowed -> use fetch keepalive (works before tel: navigation) */
      }
      if (window.fetch) {
        fetch(q, { mode: 'no-cors', keepalive: true }).catch(function () {});
      } else {
        var im = new Image(); im.src = q;
      }
    } catch (e) {}
  };
})();
