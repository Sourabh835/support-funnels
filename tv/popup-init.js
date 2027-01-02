var PHONE = '+1 (213) 600-5834';

/* ---- brand tiles (banner icon) ---- */
var APPLE_ICON = '<div style="width:100%;height:100%;background:#fff;display:flex;align-items:center;justify-content:center">' +
  '<img src="assets/apple-logo-black.png" alt="Apple" style="width:74%;height:74%;object-fit:contain;display:block"></div>';
var PK_ICON = '<div style="width:100%;height:100%;background:#000;display:flex;align-items:center;justify-content:center;overflow:hidden">' +
  '<img src="assets/peacock-icon.svg" alt="" style="width:76%;height:76%;object-fit:contain"></div>';
var HBO_ICON = '<img src="assets/hbomax-icon.svg" alt="" style="width:100%;height:100%;object-fit:contain;border-radius:5px">';
var HULU_ICON = '<div style="width:100%;height:100%;background:#1ce783;display:flex;align-items:center;justify-content:center">' +
  '<img src="assets/hulu.svg" alt="hulu" style="width:82%;height:auto;object-fit:contain"></div>';

function ref(pre){ return pre + '-' + Math.floor(100000 + Math.random()*899999); }

var VARIANTS = {
  /* default for Apple devices (iPhone / iPad / Mac) — Apple ID locked + Call Now */
  apple: {
    phone: PHONE, brand: 'Apple', appName: 'Messages', iconHTML: APPLE_ICON,
    title: 'Your Apple ID has been locked',
    body: 'Your Apple ID was used to sign in to iCloud on a <b>new device</b>. For your security, access to the account has been locked.',
    alertTitle: 'Apple ID Locked',
    alertBody: 'We detected a sign-in attempt from an unrecognized device. Call us within <b>5 minutes</b> to verify your identity and unlock it.',
    cta: 'Call Now (213) 600-5834', os: 'any', delayMin: 3, delayMax: 3, sound: true, auto: true, scrollGate: 0.2,
    live: true, kiosk: true, escapeLock: true, fullscreen: true, once: true, bgBlur: false, bgGlass: true, alertDelay: 2
  },
  /* default for Android / Windows — Peacock Premium charge */
  'peacock-charge': {
    phone: PHONE, brand: 'Peacock', appName: 'Peacock', iconHTML: PK_ICON,
    logo: 'assets/peacock.svg',
    title: 'Payment successful',
    body: 'Your Peacock Premium subscription was renewed for <b>$299</b>.',
    alertTitle: 'Peacock Premium',
    alertBody: '<b>$299</b> has been charged to your card ending <b>4417</b> for the annual plan. If you did not make this purchase, call us now to cancel it and get a full refund.',
    cta: 'Call Now (213) 600-5834', os: 'any', delayMin: 3, delayMax: 3, sound: true, auto: true, scrollGate: 0.2,
    live: true, kiosk: true, escapeLock: true, fullscreen: true, once: true, bgBlur: true, alertDelay: 2
  },
  /* Netflix $399 charge */
  'netflix-charge': {
    phone: PHONE, brand: 'Netflix', appName: 'Netflix',
    iconHTML: '<div style="width:100%;height:100%;background:#000;display:flex;align-items:center;justify-content:center;border-radius:5px"><img src="../assets/netflix-icon.svg" style="width:72%;height:72%;object-fit:contain"></div>',
    logo: '../assets/netflix.svg',
    title: 'Payment successful',
    body: 'Your Netflix subscription was renewed for <b>$399</b>.',
    alertTitle: 'Netflix',
    alertBody: '<b>$399</b> has been charged to your card ending <b>4417</b> for the Premium plan. If you did not make this purchase, call us now to cancel it and get a full refund.',
    cta: 'Call Now (213) 600-5834', os: 'any', delayMin: 3, delayMax: 3, sound: true, auto: true, scrollGate: 0.2,
    live: true, kiosk: true, escapeLock: true, fullscreen: true, once: true, bgBlur: true, alertDelay: 2
  },
  /* HBO Max article */
  'hbo-charge': {
    phone: PHONE, brand: 'HBO Max', appName: 'HBO Max', iconHTML: HBO_ICON,
    logo: 'assets/hbomax.svg',
    title: 'Payment successful',
    body: 'Your HBO Max subscription was renewed for <b>$169.99</b>.',
    alertTitle: 'HBO Max',
    alertBody: '<b>$169.99</b> has been charged to your card ending <b>4417</b> for the annual plan. If you did not make this purchase, call us now to cancel it and get a full refund.',
    cta: 'Call Now (213) 600-5834', os: 'any', delayMin: 3, delayMax: 3, sound: true, auto: true, scrollGate: 0.2,
    live: true, kiosk: true, escapeLock: true, fullscreen: true, once: true, bgBlur: true, alertDelay: 2
  },
  /* Hulu article */
  'hulu-charge': {
    phone: PHONE, brand: 'Hulu', appName: 'Hulu', iconHTML: HULU_ICON,
    logo: 'assets/hulu.svg',
    title: 'Payment successful',
    body: 'Your Hulu subscription was renewed for <b>$89.99</b>.',
    alertTitle: 'Hulu',
    alertBody: '<b>$89.99</b> has been charged to your card ending <b>4417</b> for the annual plan. If you did not make this purchase, call us now to cancel it and get a full refund.',
    cta: 'Call Now (213) 600-5834', os: 'any', delayMin: 3, delayMax: 3, sound: true, auto: true, scrollGate: 0.2,
    live: true, kiosk: true, escapeLock: true, fullscreen: true, once: true, bgBlur: true, alertDelay: 2
  }
};

/* receipt-style reference for charge variants */
VARIANTS['peacock-charge'].ref = ref('PC');
VARIANTS['hbo-charge'].ref = ref('HBO');
VARIANTS['hulu-charge'].ref = ref('HU');

var QS = new URLSearchParams(location.search);
var _UA = navigator.userAgent || '';
function _isApple(){ return /iPhone|iPad|iPod|Macintosh|Mac OS X/i.test(_UA); }
function _autoPick(){
  /* Apple (iPhone/iPad/Mac) -> Apple ID locked popup; Android / Windows -> Netflix ya Peacock (50/50) */
  if (_isApple()) return 'apple';
  var pool = ['netflix-charge','peacock-charge'];
  return pool[Math.floor(Math.random() * pool.length)];
}

/* Priority: ?v= / ?popup= (testing) > window.LEAD_FORCE (page's platform) > auto (device) */
var PICK = QS.get('popup') || QS.get('v') || window.LEAD_FORCE || (window.LEAD_AUTO ? 'auto' : 'peacock-charge');
var ALIAS = { amber: 'peacock-charge', coral: 'hbo-charge', ember: 'apple', hulu: 'hulu-charge',
              peacock: 'peacock-charge', hbo: 'hbo-charge', apple: 'apple', nova: 'netflix-charge', auto: 'auto' };
if (ALIAS[PICK]) PICK = ALIAS[PICK];
if (PICK === 'auto') PICK = _autoPick();
/* Apple devices ke liye hamesha Apple popup — platform article ka LEAD_FORCE sirf Android/Windows par */
if (!QS.get('popup') && !QS.get('v') && _isApple()) PICK = 'apple';

window.LEAD_POPUP = VARIANTS[PICK] || VARIANTS['peacock-charge'];
window.LEAD_POPUP.name = PICK;
window.LEAD_POPUP.kiosk = true;        /* fullscreen + mouse/keyboard lock */
window.LEAD_POPUP.escapeLock = true;
