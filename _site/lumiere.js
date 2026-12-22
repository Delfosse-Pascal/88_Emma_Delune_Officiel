/* Sélénophone — WebGL2 « lune de cuivre sur la face cachée ». Hors du hublot : ≤ 16 % au-dessus du fond. Repli : aurore CSS. */
(function () {
"use strict";
var D = document, H = D.documentElement, E = window.EFFETS = window.EFFETS || {}, MOD = window.MODULES || {}, cv = D.getElementById("lumiere");
var REDUIT = !!(window.matchMedia && matchMedia("(prefers-reduced-motion: reduce)").matches), api = E.lumiere = { mode: "aurore", echelle: 1, ips: 0, couleurs: [], images: 0, fige: false, figer: function () {}, reprendre: function () {} };
function aurore(raison) { H.classList.add("lumiere-aurore"); api.mode = "aurore"; api.raison = raison; }
if (!cv || !MOD.lumiere) { aurore("module absent"); return; }
if (window.matchMedia && (matchMedia("(prefers-contrast: more)").matches || matchMedia("(forced-colors: active)").matches)) { aurore("contraste renforcé"); return; }
if (window.CAPACITES && window.CAPACITES.webgl2 === false) { aurore("WebGL2 absent"); return; }

var VS = "#version 300 es\nin vec2 p;void main(){gl_Position=vec4(p,0.,1.);}";
var FS = [
  "#version 300 es",
  "precision highp float;",
  "uniform vec2 res;uniform float temps,defil,niveau,veille,intens,dpr;uniform vec2 ptr;uniform vec3 clic;",
  "uniform vec3 fond,c1,c2,c3;uniform vec4 zone;uniform float bandes[16];",
  "out vec4 o;",
  "float h1(vec2 q){return fract(sin(dot(q,vec2(12.9898,78.233)))*43758.5453);}",
  "float bruit(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h1(i),h1(i+vec2(1.,0.)),f.x),mix(h1(i+vec2(0.,1.)),h1(i+1.),f.x),f.y);}",
  "float fbm(vec2 p){float v=0.,a=.5;for(int k=0;k<4;k++){v+=a*bruit(p);p=p*2.03+1.7;a*=.5;}return v;}",
  "float bande(int k){return bandes[k&15];}",
  // cratères : une cuvette par case, bord relevé
  "float crateres(vec2 p){vec2 c=floor(p),f=fract(p)-.5;float r=h1(c),d=length(f+vec2(h1(c+3.),h1(c+7.))*.4-.2)/(.12+.28*r);",
  "  return step(.55,r)*(smoothstep(1.,.7,d)*-.5+smoothstep(.8,1.,d)*smoothstep(1.25,1.,d)*.35);}",
  // poussière de régolithe et braises de cuivre qui montent (style flamme) : une par case
  "float braises(vec2 px,float t,float s){vec2 q=px/s*9.;q.y+=t*.7;vec2 c=floor(q),f=fract(q)-.5;float r=h1(c);",
  "  f.x+=sin(t*1.3+r*40.)*.25;float d=length(f*vec2(1.,.6));return step(.87,r)*smoothstep(.08,0.,d)*(.5+.5*sin(t*2.6+r*60.));}",
  "void main(){",
  "  vec2 px=vec2(gl_FragCoord.x,res.y-gl_FragCoord.y);float t=temps,s=min(res.x,res.y);",
  // hublot du héros : la lune, éclairée en cuivre depuis le pointeur ; sa couronne suit les 16 bandes
  "  vec2 zc=zone.xy+zone.zw*.5;float zr=min(zone.z,zone.w)*.5;vec2 dz=(px-zc)/max(zr,1.);float rz=length(dz),az=atan(dz.x,-dz.y);",
  "  bool dedans=zr>0.&&rz<1.75;",
  "  vec2 lp=ptr.x>0.?(ptr-zc)/max(zr,1.):vec2(1.2,-.5);vec3 L=normalize(vec3(lp.x,-lp.y+defil,.55));",
  "  float z=sqrt(max(0.,1.-rz*rz));vec3 n=vec3(dz.x,-dz.y,z);",
  "  vec2 uv=dz*1.6+vec2(t*.004,0.);float cr=crateres(uv*3.)+crateres(uv*7.+11.)*.6,mer=fbm(uv*1.4+4.);",
  "  vec3 n2=normalize(n+vec3(dFdx(cr),-dFdy(cr),0.)*zr*.5);float dif=clamp(dot(n2,L),0.,1.);",
  "  vec3 sol=mix(vec3(.30,.30,.32),vec3(.86,.83,.78),smoothstep(.3,.7,mer))*(1.+cr*.6);",
  "  vec3 lune=sol*(dif*1.05+.04)+pow(1.-z,4.)*c1*1.3+dif*c1*.12;",
  "  int k=int(floor((az+3.14159)/6.28318*16.));float cor=exp(-max(rz-1.,0.)*5.)*(.35+bande(k)*niveau*4.+.12*fbm(vec2(az*4.,t*.2)));",
  "  vec3 couronne=mix(fond,mix(c1,vec3(.95,.93,.9),.25),clamp(cor,0.,1.));",
  "  vec3 plein=rz<1.?lune:couronne;",
  // ailleurs : nuit, étoiles, braises de cuivre, flamme au bas, anneau de cratère au clic (alunissage) — voile ≤ intens
  "  float hb=px.y/res.y,b=braises(px,t,s);",
  "  vec2 ce=floor(px/(3.*dpr));float et=step(.9965,h1(ce))*(.55+.45*sin(t*1.7+h1(ce+1.)*30.));",
  "  float fl=fbm(vec2(px.x/s*2.4,hb*2.2-t*.35));float flamme=clamp((fl-(1.-hb)*1.5+.15+niveau*.35)*2.2,0.,1.)*hb;",
  "  float age=clic.z,anneau=0.,creux=0.;if(age<1.){float rc=length(px-clic.xy),R=age*460.*dpr;anneau=(1.-age)*exp(-pow((rc-R)/(14.*dpr),2.));creux=(1.-age)*smoothstep(R,R*.6,rc)*.5;}",
  "  float I=clamp(b+flamme*.8+anneau+et*.7+niveau*.25*fbm(px/s*3.+t*.1),0.,1.);",
  "  vec3 lueur=mix(mix(c1,c2,hb),vec3(1.,.86,.7),b+anneau);",
  "  vec3 dehors=mix(fond,lueur,intens*(1.+veille*2.5)*I)*(1.-creux*intens);",
  "  vec3 col=dedans?plein:dehors;",
  "  o=vec4(col,1.);}"
].join("\n");

var gl = null;
try { gl = cv.getContext("webgl2", { alpha: false, antialias: false, depth: false, powerPreference: "low-power", preserveDrawingBuffer: false }); } catch (e) { gl = null; }
if (!gl) { aurore("contexte WebGL2 refusé"); return; }
var prog, U = {}, buf;
function compiler() {
  function sh(t, s) { var x = gl.createShader(t); gl.shaderSource(x, s); gl.compileShader(x); if (!gl.getShaderParameter(x, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(x)); return x; }
  prog = gl.createProgram(); gl.attachShader(prog, sh(gl.VERTEX_SHADER, VS)); gl.attachShader(prog, sh(gl.FRAGMENT_SHADER, FS)); gl.linkProgram(prog);
  if (!gl.getProgramParameter(prog, gl.LINK_STATUS)) throw new Error(gl.getProgramInfoLog(prog));
  gl.useProgram(prog);
  buf = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, buf); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW);
  var l = gl.getAttribLocation(prog, "p"); gl.enableVertexAttribArray(l); gl.vertexAttribPointer(l, 2, gl.FLOAT, false, 0, 0);
  "res temps defil niveau veille intens dpr ptr clic fond c1 c2 c3 zone bandes".split(" ").forEach(function (n) { U[n] = gl.getUniformLocation(prog, n); });
}
try { compiler(); } catch (e) { console.warn("lumiere.js : shader refusé", e.message); aurore("shader refusé"); return; }
api.mode = "webgl2"; H.classList.remove("lumiere-aurore");
var dbg = gl.getExtension("WEBGL_debug_renderer_info"); api.rendu = dbg ? gl.getParameter(dbg.UNMASKED_RENDERER_WEBGL) : "";

function rgb(h) { h = String(h || "#000000").trim(); if (h.charAt(0) !== "#") { var m = h.match(/[\d.]+/g) || [0, 0, 0]; return [m[0] / 255, m[1] / 255, m[2] / 255]; } return [1, 3, 5].map(function (j) { return parseInt(h.substr(j, 2), 16) / 255; }); }
var c1 = [0.78, 0.47, 0.23], c2 = [0.18, 0.19, 0.22], c3 = [0.88, 0.59, 0.35], fond = [0.047, 0.047, 0.055], niv = 0, veil = 0, ptr = [-999, -999], ptrV = [-999, -999], clic = [-999, -999, 9];
var t0 = performance.now(), tFige = REDUIT ? 0 : null, raf = 0, dernier = 0, k = 0, visible = true, echelle = 1, W = 0, Hh = 0;
function lireFond() { fond = rgb(getComputedStyle(H).getPropertyValue("--fond")); }
function taille() {
  var dpr = Math.min(window.devicePixelRatio || 1, 1.5) * echelle;
  W = Math.max(1, Math.round(innerWidth * dpr)); Hh = Math.max(1, Math.round(innerHeight * dpr));
  if (cv.width !== W || cv.height !== Hh) { cv.width = W; cv.height = Hh; }
  api.echelle = echelle;
}
function palier() { var p = E.palier || 0; echelle = p >= 2 ? 0.5 : p === 1 ? 0.75 : 1; taille(); if (api.perdu) return; if (!raf && k) image(performance.now()); if (p >= 3) aurore("garde-fou P3"); else if (api.mode === "aurore" && api.raison === "garde-fou P3") { H.classList.remove("lumiere-aurore"); api.mode = "webgl2"; demarrer(); } }
D.addEventListener("palier", palier);
addEventListener("resize", function () { taille(); if (!raf) image(performance.now()); });
D.addEventListener("pointermove", function (e) { ptr = [e.clientX, e.clientY]; }, { passive: true });
D.addEventListener("pointerdown", function (e) { clic = [e.clientX, e.clientY, 0]; clic.t = performance.now(); }, { passive: true });
D.addEventListener("ambiance", function () { var fin = performance.now() + 700; (function f() { lireFond(); if (!raf && api.mode === "webgl2") image(performance.now()); if (performance.now() < fin) requestAnimationFrame(f); })(); }); // --fond glisse en 500 ms
function vers(a, b, v) { for (var i = 0; i < 3; i++) a[i] += (b[i] - a[i]) * v; }
function image(now) {
  var et = E.etat, t = tFige != null ? tFige : (now - t0) / 1000, dt = Math.min(0.1, (now - (dernier || now)) / 1000);
  if (et) {
    var cs = et.couleurs(), lisse = tFige != null || REDUIT || !k ? 1 : Math.min(1, dt * 6); // fondu des couleurs ≈ 500 ms ; 1re image : couleurs exactes
    vers(c1, rgb(cs[0]), lisse); vers(c2, rgb(cs[1]), lisse); vers(c3, rgb(cs[2] || cs[0]), lisse);
    niv += ((REDUIT ? 0 : et.niveau || 0) - niv) * 0.3; veil += ((et.veille || 0) - veil) * (tFige != null ? 1 : 0.05);
    if (et.clic && et.clic.t > (clic.t || 0)) { clic = [et.clic.x, et.clic.y, 0]; clic.t = et.clic.t; }
    api.couleurs = cs;
  }
  if (!REDUIT) vers(ptrV, ptr, 0.15);
  var z = D.getElementById("zone-plaque"), zr = [0, 0, 0, 0];
  if (z) { var r = z.getBoundingClientRect(); if (r.bottom > 0 && r.top < innerHeight) zr = [r.left, r.top, r.width, r.height]; }
  var sx = W / innerWidth, sy = Hh / innerHeight;
  gl.viewport(0, 0, W, Hh);
  gl.uniform2f(U.res, W, Hh); gl.uniform1f(U.temps, t); gl.uniform1f(U.dpr, sx);
  var hs = D.documentElement.scrollHeight - innerHeight; gl.uniform1f(U.defil, hs > 0 && !REDUIT ? scrollY / hs : 0);
  gl.uniform1f(U.niveau, niv); gl.uniform1f(U.veille, veil); gl.uniform1f(U.intens, 0.16);
  gl.uniform2f(U.ptr, ptrV[0] * sx, ptrV[1] * sy);
  var age = clic.t ? (now - clic.t) / 900 : 9; gl.uniform3f(U.clic, clic[0] * sx, clic[1] * sy, tFige != null ? 9 : age);
  gl.uniform3fv(U.fond, fond); gl.uniform3fv(U.c1, c1); gl.uniform3fv(U.c2, c2); gl.uniform3fv(U.c3, c3);
  gl.uniform4f(U.zone, zr[0] * sx, zr[1] * sy, zr[2] * sx, zr[3] * sy);
  gl.uniform1fv(U.bandes, et && et.niveau && !REDUIT ? et.bandes : new Float32Array(16));
  gl.drawArrays(gl.TRIANGLES, 0, 3);
  api.images = ++k; dernier = now;
}
var mesures = [];
function boucle(now) {
  raf = 0;
  if (D.hidden || !visible || api.mode !== "webgl2") return;
  var veilleOn = E.etat && E.etat.veille;
  if (!veilleOn || now - dernier >= 32) { // 30 i/s en veille
    image(now);
    mesures.push(now); while (mesures.length && now - mesures[0] > 1000) mesures.shift(); api.ips = mesures.length;
  }
  raf = requestAnimationFrame(boucle);
}
function demarrer() { if (!raf && !api.fige && !REDUIT && api.mode === "webgl2") raf = requestAnimationFrame(boucle); }
D.addEventListener("visibilitychange", function () { if (!D.hidden) demarrer(); });
if ("IntersectionObserver" in window) new IntersectionObserver(function (es) { visible = es[0].isIntersecting; if (visible) demarrer(); }).observe(cv);
cv.addEventListener("webglcontextlost", function (e) { e.preventDefault(); if (raf) cancelAnimationFrame(raf); raf = 0; aurore("contexte perdu"); api.perdu = true; });
cv.addEventListener("webglcontextrestored", function () { try { compiler(); H.classList.remove("lumiere-aurore"); api.mode = "webgl2"; api.perdu = false; taille(); image(performance.now()); demarrer(); palier(); } catch (e) { aurore("restauration impossible"); } });

api.figer = function (t) { api.fige = true; tFige = t; if (raf) cancelAnimationFrame(raf); raf = 0; if (api.mode === "webgl2") image(performance.now()); };
api.reprendre = function () { api.fige = false; tFige = null; demarrer(); };
api.perdre = function () { var x = gl.getExtension("WEBGL_lose_context"); if (x) { x.loseContext(); api.retrouver = function () { x.restoreContext(); }; } };

lireFond(); palier(); taille();
image(performance.now()); // mouvement réduit : image figée, repeinte seulement au défilement (la zone suit sa section) et au changement de thème
if (REDUIT) { api.fige = true; setTimeout(function () { lireFond(); image(performance.now()); }, 300); addEventListener("scroll", function () { if (api.mode === "webgl2") image(performance.now()); }, { passive: true }); } else demarrer();
})();
