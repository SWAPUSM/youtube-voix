// Petit moteur d'animation "image par image" (meme principe que HyperFrames) :
// chaque modele expose render(t) ; render_hf.py appelle __render(t) puis fait une capture.
const P = JSON.parse(decodeURIComponent(location.hash.slice(1) || "%7B%7D"));
const W = P.w || 1920, H = P.h || 1080, DUR = P.dur || 6, D = P.data || {}, CUES = P.cues || {};
const V = H > W;  // vertical (Shorts)
const TH = Object.assign({accent: [255, 112, 24], gold: [255, 196, 70]}, P.theme || {});
const rgb = (c, a = 1) => `rgba(${c[0]},${c[1]},${c[2]},${a})`;
const ACC = rgb(TH.accent), GOLD = rgb(TH.gold);
document.documentElement.style.setProperty("--acc", ACC);
document.documentElement.style.setProperty("--gold", GOLD);
document.documentElement.style.setProperty("--W", W + "px");
document.documentElement.style.setProperty("--H", H + "px");
document.documentElement.style.setProperty("--u", (Math.min(W, H) / 1080) + "px");  // unite : 1080p = 1px
if (V) document.documentElement.classList.add("v");

const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
const lerp = (a, b, p) => a + (b - a) * p;
const prog = (t, st, len) => clamp((t - st) / Math.max(len, 1e-6));
const eOut = p => 1 - Math.pow(1 - p, 3);
const eIn = p => p * p * p;
const eInOut = p => p < .5 ? 4 * p * p * p : 1 - Math.pow(-2 * p + 2, 3) / 2;
const eExpo = p => p >= 1 ? 1 : 1 - Math.pow(2, -10 * p);
const eBack = p => { const c1 = 1.70158, c3 = c1 + 1; return 1 + c3 * Math.pow(p - 1, 3) + c1 * Math.pow(p - 1, 2); };
const eElastic = p => p === 0 || p === 1 ? p : Math.pow(2, -10 * p) * Math.sin((p * 10 - .75) * (2 * Math.PI) / 3) + 1;
const cue = (k, d) => (CUES[k] !== undefined ? CUES[k] : d);
const $ = s => document.querySelector(s);
const $$ = s => [...document.querySelectorAll(s)];
function rnd(seed) { let s = seed >>> 0; return () => ((s = (s * 1664525 + 1013904223) >>> 0) / 4294967296); }
function fmt(v, dec = 0) { return v.toLocaleString("en-US", {minimumFractionDigits: dec, maximumFractionDigits: dec}); }
function el(tag, cls, parent, html) { const e = document.createElement(tag); if (cls) e.className = cls; if (html !== undefined) e.innerHTML = html; (parent || document.body).appendChild(e); return e; }
function img(src) { return src ? "file://" + src : ""; }
// sortie douce a la fin du plan (le moteur ajoute sa propre transition)
function outro(t) { return 1; }
window.__ready = false;
