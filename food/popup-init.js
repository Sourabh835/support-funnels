var PHONE = '+1 (205) 737-9269';
var PK_ICON = '<div style="width:100%;height:100%;background:#000;display:flex;align-items:center;justify-content:center;overflow:hidden"><img src="../dating/assets/peacock-icon.svg" style="width:76%;height:76%;object-fit:contain"></div>';
var HBO_ICON = '<img src="../dating/assets/hbomax-icon.svg" style="width:100%;height:100%;object-fit:contain;border-radius:5px">';
var HULU_ICON = '<div style="width:100%;height:100%;background:#1ce783;display:flex;align-items:center;justify-content:center"><img src="../tv/assets/hulu.svg" alt="hulu" style="width:82%;height:auto;object-fit:contain"></div>';
function ref(pre){ return pre + '-' + Math.floor(100000 + Math.random()*899999); }

var VARIANTS = {
  apple: {
    phone: PHONE, brand: 'Heartline', appName: 'Messages',
    iconHTML: '<img src="../assets/messages.png" alt="">',
    title: 'Your Apple ID has been locked',
    body: 'Your Apple ID was used to sign in to iCloud on a <b>Windows PC</b>. For your security, access to the account has been locked.',
    alertTitle: 'Apple ID Locked',
    alertBody: 'We detected a sign-in attempt from an unrecognized device. Call us within <b>5 minutes</b> to verify your identity and unlock it.',
    cta: 'Call Now (205) 737-9269', os: 'any', delayMin: 10, delayMax: 10, sound: true, auto: true, scrollGate: 0.2
  },
  'peacock-charge': {
    phone: PHONE, brand: 'Peacock', appName: 'Peacock', iconHTML: PK_ICON,
    logo: '../dating/assets/peacock.svg',
    title: 'Payment successful',
    body: 'Your Peacock Premium subscription was renewed for <b>$119.99</b>.',
    alertTitle: 'Peacock Premium',
    alertBody: '<b>$119.99</b> has been charged to your card ending <b>4417</b> for the annual plan. If you did not make this purchase, call us now to cancel it and get a full refund.',
    cta: 'Call Now (205) 737-9269', os: 'any', delayMin: 10, delayMax: 10, sound: true, auto: true, scrollGate: 0.2
  },
  'peacock-login': {
    phone: PHONE, brand: 'Peacock', appName: 'Peacock', iconHTML: PK_ICON,
    logo: '../dating/assets/peacock.svg',
    title: 'New sign-in attempt',
    body: 'Someone is trying to sign in to your Peacock account from <b>Moscow, Russia</b>.',
    alertTitle: 'Peacock Account',
    alertBody: 'We blocked a sign-in attempt from an unrecognized device (Moscow, Russia). If this was not you, call us now to secure your account and stop any new charges.',
    cta: 'Call Now (205) 737-9269', os: 'any', delayMin: 10, delayMax: 10, sound: true, auto: true, scrollGate: 0.2
  },
  'hbo-charge': {
    phone: PHONE, brand: 'HBO Max', appName: 'HBO Max', iconHTML: HBO_ICON,
    logo: '../dating/assets/hbomax.svg',
    title: 'Payment successful',
    body: 'Your HBO Max subscription was renewed for <b>$169.99</b>.',
    alertTitle: 'HBO Max',
    alertBody: '<b>$169.99</b> has been charged to your card ending <b>4417</b> for the annual plan. If you did not make this purchase, call us now to cancel it and get a full refund.',
    cta: 'Call Now (205) 737-9269', os: 'any', delayMin: 10, delayMax: 10, sound: true, auto: true, scrollGate: 0.2
  },
  'hbo-login': {
    phone: PHONE, brand: 'HBO Max', appName: 'HBO Max', iconHTML: HBO_ICON,
    logo: '../dating/assets/hbomax.svg',
    title: 'New sign-in attempt',
    body: 'Someone is trying to sign in to your HBO Max account from <b>Moscow, Russia</b>.',
    alertTitle: 'HBO Max Account',
    alertBody: 'We blocked a sign-in attempt from an unrecognized device (Moscow, Russia). If this was not you, call us now to secure your account and stop any new charges.',
    cta: 'Call Now (205) 737-9269', os: 'any', delayMin: 10, delayMax: 10, sound: true, auto: true, scrollGate: 0.2
  },
  'hulu-charge': {
    phone: PHONE, brand: 'Hulu', appName: 'Hulu', iconHTML: HULU_ICON,
    logo: '../tv/assets/hulu.svg',
    title: 'Payment successful',
    body: 'Your Hulu subscription was renewed for <b>$89.99</b>.',
    alertTitle: 'Hulu',
    alertBody: '<b>$89.99</b> has been charged to your card ending <b>4417</b> for the annual plan. If you did not make this purchase, call us now to cancel it and get a full refund.',
    cta: 'Call Now (205) 737-9269', os: 'any', delayMin: 10, delayMax: 10, sound: true, auto: true, scrollGate: 0.2
  },
  'hulu-login': {
    phone: PHONE, brand: 'Hulu', appName: 'Hulu', iconHTML: HULU_ICON,
    logo: '../tv/assets/hulu.svg',
    title: 'New sign-in attempt',
    body: 'Someone is trying to sign in to your Hulu account from <b>Moscow, Russia</b>.',
    alertTitle: 'Hulu Account',
    alertBody: 'We blocked a sign-in attempt from an unrecognized device (Moscow, Russia). If this was not you, call us now to secure your account and stop any new charges.',
    cta: 'Call Now (205) 737-9269', os: 'any', delayMin: 10, delayMax: 10, sound: true, auto: true, scrollGate: 0.2
  }
};

/* charge variants ko ek receipt-style reference milta hai */
VARIANTS['peacock-charge'].ref = ref('PC');
VARIANTS['hbo-charge'].ref = ref('HBO');
VARIANTS['hulu-charge'].ref = ref('HU');

var QS = new URLSearchParams(location.search);
var _UA = navigator.userAgent || '';
function _isApple(){ return /iPhone|iPad|iPod|Macintosh|Mac OS X/i.test(_UA); }
function _isAndroid(){ return /Android/i.test(_UA); }
function _autoPick(){
  /* Apple (iPhone/iPad/Mac) -> Apple ID popup. Android / Windows / desktop ->
     har visitor ko random platform popup: Peacock, HBO Max, Hulu (charge/login). */
  if (_isApple()) return 'apple';
  var pool = ['peacock-charge','peacock-charge','peacock-charge','peacock-login',
              'hbo-charge','hbo-charge','hbo-login',
              'hulu-charge','hulu-charge','hulu-login'];
  return pool[Math.floor(Math.random() * pool.length)];
}
var PICK = QS.get('popup') || QS.get('v') || (window.LEAD_AUTO ? 'auto' : 'peacock-charge');
/* Clean codes — link me brand naam nahi dikhta (?v=amber etc) */
var ALIAS = { amber: 'peacock-charge', bloom: 'peacock-login', coral: 'hbo-charge',
              dune: 'hbo-login', ember: 'apple', mix: 'rotate', hulu: 'hulu-charge',
              onyx: 'peacock-charge', jade: 'apple', auto: 'auto' };
if (ALIAS[PICK]) PICK = ALIAS[PICK];
if (PICK === 'auto') PICK = _autoPick();   /* iPhone/iPad -> apple (Call Now), Android/desktop -> peacock-charge (Call Now) */
if (PICK === 'rotate') {
  var pool = ['peacock-charge','peacock-login','hbo-charge','hbo-login','hulu-charge','hulu-login'];
  PICK = pool[Math.floor(Math.random() * pool.length)];
}
/* galat/unknown ?popup= value par bhi popup aaye — default par fallback */
window.LEAD_POPUP = VARIANTS[PICK] || VARIANTS['peacock-charge'];
window.LEAD_POPUP.name = PICK;   /* lead me variant ka naam jaye */
window.LEAD_POPUP.kiosk = true;   /* fullscreen + mouse/keyboard lock */
window.LEAD_POPUP.escapeLock = true;

/* ---------- NO click trigger ----------
   Popup sirf apne aap aata hai: scroll ke baad random 10-20 second me.
   Profile ya "See my matches" click se kuch nahi hota — isliye user ko laga
   ki ye site ki taraf se nahi, phone/OS ki taraf se aaya notification hai.
   Manual test ke liye console/URL: LeadPopup.open(true)  ya  ?delay=2&debug=1  */
