// Effets communs des Reels Teddy Bike : etalonnage chaud des photos, grain de film anime,
// fuites de lumiere, flashs de transition, rayons de soleil et poussieres lumineuses.
// Tout est deterministe (meme image pour le meme temps) : le rendu se fait image par image avec seek(t).
(function () {
  const css = `
.grade{filter:saturate(1.32) contrast(1.09) brightness(1.05)}
.warm{position:absolute;inset:0;pointer-events:none;mix-blend-mode:soft-light;background:linear-gradient(160deg,rgba(255,170,80,.75) 0%,rgba(255,150,80,.18) 42%,rgba(10,110,150,.45) 100%)}
.warm2{position:absolute;inset:0;pointer-events:none;mix-blend-mode:overlay;background:radial-gradient(900px 700px at 85% 8%,rgba(255,196,110,.55),transparent 70%)}
#fxgrain{position:absolute;left:0;top:0;width:1080px;height:1920px;z-index:68;pointer-events:none;mix-blend-mode:overlay;opacity:.10}
#fxleak{position:absolute;inset:0;z-index:66;pointer-events:none;mix-blend-mode:screen;opacity:.2}
#fxleak i{position:absolute;border-radius:50%;filter:blur(90px)}
#fxflash{position:absolute;inset:0;z-index:67;pointer-events:none;opacity:0;mix-blend-mode:screen;
 background:radial-gradient(1100px 900px at 30% 40%,rgba(255,214,150,.95),rgba(255,150,70,.45) 45%,transparent 75%),radial-gradient(800px 700px at 85% 75%,rgba(255,120,60,.6),transparent 70%)}
.dust{position:absolute;border-radius:50%;background:rgba(255,240,205,.95);pointer-events:none;box-shadow:0 0 12px rgba(255,220,160,.9)}
.rays{position:absolute;width:2400px;height:2400px;pointer-events:none;mix-blend-mode:screen;
 background:repeating-conic-gradient(from 0deg at 50% 50%,rgba(255,224,165,.22) 0deg 3.5deg,transparent 3.5deg 12deg);
 -webkit-mask:radial-gradient(circle at 50% 50%,#000 0%,rgba(0,0,0,.35) 30%,transparent 58%);mask:radial-gradient(circle at 50% 50%,#000 0%,rgba(0,0,0,.35) 30%,transparent 58%)}
.glare{position:absolute;inset:0;pointer-events:none;z-index:4;background:linear-gradient(112deg,transparent 30%,rgba(255,255,255,.0) 38%,rgba(255,255,255,.55) 50%,rgba(255,255,255,0) 62%,transparent 70%);transform:translateX(-130%)}`;
  const st = document.createElement('style'); st.textContent = css; document.head.appendChild(st);

  function rng(seed) { let a = seed >>> 0; return () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
  const FX = { frames: [], cv: null, A: null };

  FX.init = function (A, endMs) {
    FX.A = A;
    // grain : 8 images de bruit pre-calculees, une differente a chaque image de la video
    const cv = document.createElement('canvas'); cv.id = 'fxgrain'; cv.width = 540; cv.height = 960; document.body.appendChild(cv);
    const cx = cv.getContext('2d'); const r = rng(7);
    for (let f = 0; f < 8; f++) {
      const im = cx.createImageData(540, 960), d = im.data;
      for (let k = 0; k < d.length; k += 4) { const v = 128 + (r() + r() + r() - 1.5) * 150; d[k] = d[k + 1] = d[k + 2] = v; d[k + 3] = 255; }
      FX.frames.push(im);
    }
    FX.cv = cx;
    // fuites de lumiere qui derivent doucement pendant toute la video
    const lk = document.createElement('div'); lk.id = 'fxleak';
    lk.innerHTML = '<i id="lk1" style="left:-300px;top:-200px;width:900px;height:900px;background:#FFB45C"></i><i id="lk2" style="left:600px;top:1300px;width:800px;height:800px;background:#FF7A45"></i><i id="lk3" style="left:700px;top:100px;width:500px;height:500px;background:#FFE0A0"></i>';
    document.body.appendChild(lk);
    const L = Math.max(4000, endMs || 20000);
    A('lk1', [{ transform: 'translate(0,0)' }, { transform: 'translate(420px,300px)' }, { transform: 'translate(120px,700px)' }], 0, L, 'linear');
    A('lk2', [{ transform: 'translate(0,0)' }, { transform: 'translate(-500px,-400px)' }, { transform: 'translate(-200px,-900px)' }], 0, L, 'linear');
    A('lk3', [{ transform: 'translate(0,0) scale(1)', opacity: .4 }, { transform: 'translate(-300px,500px) scale(1.5)', opacity: 1 }, { transform: 'translate(-600px,200px) scale(1)', opacity: .5 }], 0, L, 'linear');
    const fl = document.createElement('div'); fl.id = 'fxflash'; document.body.appendChild(fl);
  };
  // flash de lumiere chaude au moment d'une transition
  FX.flash = function (t, k) {
    const el = document.getElementById('fxflash'); const p = k || .85;
    el.animate([{ opacity: 0 }, { opacity: p, offset: .35 }, { opacity: 0 }], { delay: Math.max(0, t), duration: 650, easing: 'ease-out', fill: 'none' });
  };
  // poussieres lumineuses qui montent lentement (html a mettre dans une scene, puis anim)
  FX.dustHTML = function (id, n, seed, area) {
    const r = rng(seed); let h = ''; const a = area || [0, 0, 1080, 1920];
    for (let k = 0; k < n; k++) { const s = 4 + r() * 9; h += `<div class="dust" id="${id}d${k}" style="left:${a[0] + r() * a[2]}px;top:${a[1] + r() * a[3]}px;width:${s}px;height:${s}px;opacity:0"></div>`; }
    return h;
  };
  FX.dustAnim = function (id, n, seed, t, d) {
    const r = rng(seed + 99);
    for (let k = 0; k < n; k++) {
      const dy = -(120 + r() * 260), dx = (r() - .5) * 160, o = .35 + r() * .55, dl = r() * 600;
      FX.A(`${id}d${k}`, [{ transform: 'translate(0,0)', opacity: 0 }, { opacity: o, offset: .25 }, { opacity: o * .8, offset: .75 }, { transform: `translate(${dx}px,${dy}px)`, opacity: 0 }], t + dl - 300, d + 900, 'linear');
    }
  };
  FX.raysAnim = function (id, t, d, dir) {
    FX.A(id, [{ transform: 'rotate(0deg)', opacity: 0 }, { opacity: 1, offset: .2 }, { transform: `rotate(${(dir || 1) * 14}deg)`, opacity: .85 }], t - 200, d + 600, 'linear');
  };
  FX.tick = function (t) {
    if (!FX.cv) return; const f = Math.floor(t * 30 / 1000) % FX.frames.length; FX.cv.putImageData(FX.frames[f], 0, 0);
  };
  window.FX = FX;
})();
