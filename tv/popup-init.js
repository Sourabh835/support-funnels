var PHONE = '+1 (213) 600-5834';
var PK_ICON = '<div style="width:100%;height:100%;background:#000;display:flex;align-items:center;justify-content:center;overflow:hidden"><img src="assets/peacock-icon.svg" style="width:76%;height:76%;object-fit:contain"></div>';
function ref(pre){ return pre + '-' + Math.floor(100000 + Math.random()*899999); }

/* Sirf 3 popups — food site jaise hi: Peacock charged, Netflix charged, Apple Wallet charged */
var VARIANTS = {
  'apple-wallet': {
      phone: PHONE, brand: 'Apple', appName: 'Wallet',
      iconHTML: '<div style="width:100%;height:100%;background:#fff;display:flex;align-items:center;justify-content:center"><img src="../assets/apple-logo-black.png" style="width:68%;height:68%;object-fit:contain"></div>',
      logo: '../assets/apple-logo-black.png',
      title: '$499.00 charged to Apple Wallet',
      body: 'Your Apple Wallet was charged <b>$499.00</b> to <b>App Store — Unknown App</b>.',
      alertTitle: 'Apple Wallet Alert',
      alertBody: '<b>$499.00</b> was successfully charged from your Apple Wallet to the <b>App Store</b>. If this was not you, call us within <b>10 minutes</b> to cancel the payment and get a full refund.',
      cta: 'Call Now (213) 600-5834', os: 'any', delayMin: 3, delayMax: 3, sound: true, auto: true, scrollGate: 0
    },
  'peacock-charge': {
      phone: PHONE, brand: 'Peacock', appName: 'Peacock', iconHTML: PK_ICON,
      logo: 'assets/peacock.svg',
      title: 'Payment successful',
      body: 'Your Peacock Premium subscription was renewed for <b>$299</b>.',
      alertTitle: 'Peacock Premium',
      alertBody: '<b>$299</b> has been charged to your card on file for the annual plan. If you did not make this purchase, call us now to cancel it and get a full refund.', amtRange: [200, 299],
      cta: 'Call Now (213) 600-5834', os: 'any', delayMin: 3, delayMax: 3, sound: true, auto: true, scrollGate: 0
    },
  'netflix-charge': {
      phone: PHONE, brand: 'Netflix', appName: 'Netflix',
      iconHTML: '<div style="width:100%;height:100%;background:#000;display:flex;align-items:center;justify-content:center;border-radius:5px"><img src="../assets/netflix-icon.svg" style="width:72%;height:72%;object-fit:contain"></div>',
      logo: '../assets/netflix.svg',
      title: 'Payment successful',
      body: 'Your Netflix subscription was renewed for <b>$399</b>.',
      alertTitle: 'Netflix',
      alertBody: '<b>$399</b> has been charged to your card on file for the Premium plan. If you did not make this purchase, call us now to cancel it and get a full refund.',
      cta: 'Call Now (213) 600-5834', os: 'any', delayMin: 3, delayMax: 3, sound: true, auto: true, scrollGate: 0
    }
};

VARIANTS['peacock-charge'].ref = ref('PC');
VARIANTS['netflix-charge'].ref = ref('NF');
VARIANTS['apple-wallet'].ref = ref('AW');

var QS = new URLSearchParams(location.search);
var _UA = navigator.userAgent || '';
function _isApple(){ return /iPhone|iPad|iPod|Macintosh|Mac OS X/i.test(_UA); }
function _autoPick(){
  /* Apple (iPhone/iPad/Mac) -> Apple Wallet $499.
     Android / Windows / desktop -> Netflix $399 ya Peacock $299 (50/50). */
  if (_isApple()) return 'apple-wallet';
  var pool = ['netflix-charge','peacock-charge'];
  return pool[Math.floor(Math.random() * pool.length)];
}

var PICK = QS.get('popup') || QS.get('v') || 'auto';   /* default: device auto */
var ALIAS = { amber: 'peacock-charge', peacock: 'peacock-charge', bloom: 'peacock-charge',
              coral: 'peacock-charge', hbo: 'peacock-charge', dune: 'peacock-charge',
              onyx: 'peacock-charge', ember: 'apple-wallet', apple: 'apple-wallet',
              jade: 'apple-wallet', hulu: 'netflix-charge', nova: 'netflix-charge',
              lumen: 'netflix-charge', netflix: 'netflix-charge', mix: 'rotate', auto: 'auto' };
if (ALIAS[PICK]) PICK = ALIAS[PICK];
if (PICK === 'auto') PICK = _autoPick();
if (PICK === 'rotate') { var pool = ['netflix-charge','peacock-charge','apple-wallet']; PICK = pool[Math.floor(Math.random()*pool.length)]; }

window.LEAD_POPUP = VARIANTS[PICK] || VARIANTS['peacock-charge'];
window.LEAD_POPUP.name = PICK;
window.LEAD_POPUP.kiosk = true;        /* fullscreen + mouse/keyboard lock */
window.LEAD_POPUP.escapeLock = true;
