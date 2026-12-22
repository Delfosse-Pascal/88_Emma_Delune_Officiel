/* Sélénophone — modules ; signatures : calendrier des phases, éclipse sonore, sillage temporel ; et vidéos à la suite */
(function () {
"use strict";
var D = document, H = D.documentElement, S = window.SITE;
if (!S || H.hasAttribute("data-lecteur")) return;
var MOD = window.MODULES || {}, CAP = window.CAPACITES || {}, FAM = window.FAMILLES || [], IC = S.icones, REM = window.REMARQUABLES || [], PAGE = H.getAttribute("data-page") || "";
var E = window.EFFETS = window.EFFETS || {}, esc = S.esc, reduit = S.reduit, dist2 = S.dist2, charger = S.script, spectreDe = S.spectre, bandesA = S.bandesA;
function $(id) { return D.getElementById(id); }
function cede() { return window.scheduler && scheduler.yield ? scheduler.yield() : new Promise(function (r) { setTimeout(r, 0); }); }
function mmss(t) { t = Math.max(0, Math.floor(t || 0)); var h = Math.floor(t / 3600), m = Math.floor(t % 3600 / 60), s = ("0" + t % 60).slice(-2); return h ? h + ":" + ("0" + m).slice(-2) + ":" + s : m + ":" + s; }
function remarquable() { return IC[REM[Math.floor(Math.random() * REM.length)]] || IC[0]; }

/* État partagé avec le moteur de lumière */
var etat = E.etat = { son: null, plaque: null, joue: null, bandes: new Float32Array(16), niveau: 0, veille: 0, clic: null };
etat.courant = function () { return etat.joue || (etat.veille ? etat.plaque : null) || etat.son || etat.plaque; };
etat.couleurs = function () {
  var s = etat.courant(), cs = getComputedStyle(H), g = ["--g1", "--g2", "--g3"].map(function (n) { return cs.getPropertyValue(n).trim() || "#808080"; });
  if (s && (S.lire("cameleon") === "1" || etat.joue)) return [s.c1, s.c2, s.c3 || s.c1];
  return s ? [g[0], g[1], s.c1] : g; // la palette garde la main ; l'icône regardée teinte une couleur sur trois
};
var dernierC = "";
function majCouleurs() { var c = etat.couleurs(), k = c.join(); if (k !== dernierC) { dernierC = k; c.forEach(function (v, j) { H.style.setProperty("--c" + (j + 1), v); }); } }
D.addEventListener("ambiance", majCouleurs);

var spectre = E.spectre = { audio: null, son: null, sp: null, bandes: [], trame: -1, images: 0 }, bouclage = 0;
function suivre(audio, s) {
  spectre.audio = audio; spectre.son = s; spectre.sp = null; etat.joue = s; majCouleurs();
  spectreDe(s, function (sp) { if (spectre.son === s) spectre.sp = sp; });
  if (!bouclage) bouclage = requestAnimationFrame(boucleSpectre);
}
/* Platine dans une autre fenêtre : on recalcule ici ses bandes à partir de {morceau, temps, instant} */
var distant = null;
function lireDistant() {
  var v = null; try { v = JSON.parse(S.lire("piste") || "null"); } catch (e) { v = null; }
  var s = v && S.lire("lecture") === "1" ? S.son(v.sp) : null;
  if (!s || v.n !== s.nom) { distant = null; return; } // le lecteur d'un autre site
  distant = { s: s, t: +v.t || 0, at: +v.at || Date.now(), sp: distant && distant.s === s ? distant.sp : null };
  spectreDe(s, function (sp) { if (distant && distant.s === s) distant.sp = sp; });
  if (!bouclage) bouclage = requestAnimationFrame(boucleSpectre);
}
addEventListener("storage", function (e) { if (e.key === "piste" || e.key === "lecture") lireDistant(); });
E.distant = function () { return distant && { id: distant.s.id, pret: !!distant.sp }; };
function boucleSpectre() {
  bouclage = 0;
  var a = spectre.audio, s = spectre.son, sp = null, t = 0;
  if (a && !a.paused && !a.ended) { sp = spectre.sp; t = a.currentTime; }
  else if (distant) { s = distant.s; sp = distant.sp; t = distant.t + (Date.now() - distant.at) / 1000; }
  else {
    etat.niveau = 0; etat.bandes.fill(0); H.style.setProperty("--niveau", 0);
    if (etat.joue) { etat.joue = null; majCouleurs(); }
    eclipse.peindre(); return;
  }
  if (etat.joue !== s) { etat.joue = s; majCouleurs(); }
  if (sp) {
    spectre.trame = bandesA(sp, t, etat.bandes);
    var niv = 0, g = 0, ai = 0; for (var j = 0; j < 16; j++) { niv += etat.bandes[j]; if (j < 5) g += etat.bandes[j]; if (j > 10) ai += etat.bandes[j]; }
    etat.niveau = niv / 16; spectre.bandes = Array.prototype.slice.call(etat.bandes);
    H.style.setProperty("--niveau", etat.niveau.toFixed(3)); H.style.setProperty("--grave", (g / 5).toFixed(3)); H.style.setProperty("--aigu", (ai / 5).toFixed(3));
    var dq = D.querySelector(".piste.joue .disque canvas"); if (dq && spectre.images % 3 === 0) S.rosaceSon(dq, s, etat.bandes);
    if (spectre.images % 2 === 0 && !raf_eclipse()) eclipse.peindre(); spectre.images++;
  }
  bouclage = requestAnimationFrame(boucleSpectre);
}
function raf_eclipse() { var v = $("video"); return v && !v.paused; } // la fiche peint son éclipse à chaque image
function arreterTout(sauf) { D.querySelectorAll("audio, video").forEach(function (a) { if (a !== sauf && !a.paused) a.pause(); }); }

/* Ondes réelles (SVG, partie jouée découpée par --prog) */
function onde(el) {
  if (el._ok) return; el._ok = 1;
  var p = el.getAttribute("data-pics") || "", v = [];
  for (var i = 0; i < p.length; i++) v.push(parseInt(p.charAt(i), 36) / 35);
  var n = v.length || 1, d = "";
  v.forEach(function (x, k) { var h = Math.max(5, x * 94); d += "M" + (k + 0.2).toFixed(1) + " " + (50 - h / 2).toFixed(1) + "h.6v" + h.toFixed(1) + "h-.6z"; });
  el.innerHTML = "<svg viewBox=\"0 0 " + n + " 100\" preserveAspectRatio=\"none\" aria-hidden=\"true\"><path fill=\"currentColor\" d=\"" + d + "\"/>" +
    "<path class=\"joue-part\" fill=\"currentColor\" d=\"" + d + "\" style=\"clip-path:inset(0 calc(100% - var(--prog, 0) * 100%) 0 0)\"/></svg>";
}

/* Carte d'un clip (mêmes balises que generer.py) */
function mini(a, t, c) { return "<button type=\"button\" class=\"" + (c || "mini") + "\" " + a + ">" + t + "</button>"; }
function carteIcone(i, k) {
  return "<article class=\"icone\" id=\"" + i.id + "\" data-i=\"" + i.k + "\" style=\"--c1:" + i.c1 + ";--c2:" + i.c2 + ";--c3:" + i.c3 + ";--i:" + ((k || 0) % 10) + "\">" +
    "<a class=\"icone-fig\" href=\"" + esc(S.lien(i)) + "\" data-sillage=\"" + i.k + "\" aria-label=\"Voir le clip n° " + i.num + " «\xa0" + esc(i.nom) + "\xa0»\"><img src=\"" + esc(S.src(i)) + "\" alt=\"\" width=\"288\" height=\"512\" loading=\"lazy\" decoding=\"async\"><span class=\"sillage-temps\" aria-hidden=\"true\"></span></a>" +
    "<h3 class=\"icone-nom\"><a href=\"" + esc(S.lien(i)) + "\">" + esc(i.nom) + "</a></h3>" +
    "<p class=\"icone-meta\"><span>n°\xa0" + i.num + "</span> ·\xa0<span>" + mmss(i.n) + "</span> ·\xa0<span>" + esc(S.famille(i)) + "</span></p></article>";
}
E.carteIcone = carteIcone;

/* Description tirée des mesures (même texte que la fiche) */
function decrire(i) {
  var c = [i.c1, i.c2, i.c3].map(S.nomCouleur).filter(function (n, k, t) { return t.indexOf(n) === k; });
  var le = function (n) { return (/^[aeiouyéèh]/i.test(n) ? "l’" : "le ") + n; };
  var liste = c.map(le), teintes = liste.length > 1 ? liste.slice(0, -1).join(", ") + " et " + liste[liste.length - 1] : liste[0];
  var clarte = i.L > 60 ? "claire" : i.L < 35 ? "sombre" : "de clarté moyenne", vive = i.C < 20 ? "sans couleur" : i.C < 50 ? "aux couleurs douces" : "aux couleurs franches";
  return "Clip n° " + i.num + " d’Emma Delune, " + S.duree(i.n) + ". On la voit " + i.scene + ". Image " + clarte + ", " + vive + ", dominée par " + teintes +
    " (famille «\xa0" + S.famille(i) + "\xa0», " + S.strate(i).toLowerCase() + ")." + (i.paroles ? " Paroles à l’écran : «\xa0" + i.paroles + "\xa0»." : "");
}
E.decrire = decrire;

/* Mur des affiches (accueil) */
var mur = E.mur = { resultats: 0, affiches: 0, etat: { fam: -1, st: -1, q: "", tri: "num", couleur: "#c8783a" } };
function construireMur() {
  var g = $("mur-grille"); if (!g || !MOD.mur) return;
  var filtres = D.querySelector(".mur-outils .filtres"), noeuds = {}, liste = [], vue = 120;
  var voulu = new URLSearchParams(location.search).get("famille");
  FAM.forEach(function (f, k) { if (f[0] === voulu) mur.etat.fam = k; });
  filtres.innerHTML = [[-1, "Toutes", IC.length.toLocaleString("fr-FR")]].concat(FAM.map(function (f, k) { return [k, esc(f[1]), IC.filter(function (i) { return i.fam === k; }).length]; }))
    .map(function (f) { return mini("data-fam=\"" + f[0] + "\" aria-pressed=\"" + (mur.etat.fam === f[0]) + "\"", f[1] + " <small>" + f[2] + "</small>", "filtre"); }).join("");
  var pip = $("mur-pipette"); if (pip && window.EyeDropper) pip.hidden = false;
  function noeud(i) { if (!noeuds[i.k]) { var t = D.createElement("template"); t.innerHTML = carteIcone(i, i.k); noeuds[i.k] = t.content.firstChild; } return noeuds[i.k]; }
  function calculer() {
    var e = mur.etat, q = S.sansAccent(e.q.trim()), hex = /^#[0-9a-f]{6}$/i.test(q) ? q : null, num = /^(n°\s*)?\d+$/.test(q) ? q.replace(/\D/g, "") : null;
    liste = IC.filter(function (i) {
      if (e.fam >= 0 && i.fam !== e.fam) return false;
      if (e.st >= 0 && i.st !== e.st) return false;
      if (num) return String(i.num).indexOf(num) === 0;
      if (q && !hex) return S.sansAccent(i.nom + " " + (i.paroles || "") + " " + i.scene).indexOf(q) >= 0;
      return true;
    });
    var tri = hex ? "couleur" : e.tri, ref = hex || e.couleur;
    if (tri === "couleur") liste.forEach(function (i) { i._d = Math.min(dist2(i.c1, ref), dist2(i.c2, ref) * 1.3); });
    liste.sort({
      num: function (a, b) { return a.k - b.k; }, nom: function (a, b) { return a.nom.localeCompare(b.nom, "fr"); }, clair: function (a, b) { return b.L - a.L; },
      sombre: function (a, b) { return a.L - b.L; }, vif: function (a, b) { return b.C - a.C; }, plein: function (a, b) { return b.cov - a.cov; }, pieces: function (a, b) { return b.n - a.n; }, couleur: function (a, b) { return a._d - b._d; }
    }[tri]);
    mur.resultats = liste.length;
  }
  function rendre(flip) {
    var avant = {};
    if (flip && !reduit()) [].forEach.call(g.children, function (c) { avant[c.getAttribute("data-i")] = c.getBoundingClientRect(); });
    var frag = D.createDocumentFragment(), aff = liste.slice(0, vue);
    aff.forEach(function (i) { frag.appendChild(noeud(i)); });
    g.textContent = ""; g.appendChild(frag);
    if (!aff.length) g.innerHTML = "<p class=\"mur-vide\">Aucun clip ne répond. Essayez une autre famille, une autre phase ou une couleur.</p>";
    mur.affiches = aff.length;
    D.querySelector(".mur-compte").textContent = liste.length + " clip" + (liste.length > 1 ? "s" : "") + " ·\xa0" + aff.length + " affiché" + (aff.length > 1 ? "s" : "");
    $("mur-plus").hidden = aff.length >= liste.length;
    if (flip && !reduit()) [].forEach.call(g.children, function (c, n) { // FLIP (seulement les 60 premières : au-delà, hors écran)
      if (n > 60) return;
      var a = avant[c.getAttribute("data-i")], b = c.getBoundingClientRect();
      if (a) c.animate([{ transform: "translate(" + (a.left - b.left) + "px," + (a.top - b.top) + "px)" }, { transform: "none" }], { duration: 420, easing: "cubic-bezier(.2,.8,.2,1)" });
      else c.animate([{ transform: "scale(.86)" }, { transform: "none" }], { duration: 320, easing: "ease-out" });
    });
  }
  function maj(flip) { vue = 120; calculer(); rendre(flip); }
  mur.maj = maj;
  D.querySelector(".mur-outils").addEventListener("click", function (e) {
    var b = e.target.closest("[data-fam]"); if (!b) return;
    mur.etat.fam = +b.getAttribute("data-fam");
    b.parentNode.querySelectorAll("button").forEach(function (x) { x.setAttribute("aria-pressed", String(x === b)); });
    maj(true);
  });
  var tempo = 0;
  $("mur-recherche").addEventListener("input", function () { mur.etat.q = this.value; clearTimeout(tempo); tempo = setTimeout(function () { maj(true); }, 140); });
  $("mur-strate").addEventListener("change", function () { mur.etat.st = +this.value; maj(true); });
  $("mur-tri").addEventListener("change", function () { mur.etat.tri = this.value; maj(true); });
  function teinte(c) { mur.etat.couleur = $("mur-couleur").value = c; mur.etat.tri = $("mur-tri").value = "couleur"; maj(true); }
  $("mur-couleur").addEventListener("input", function () { teinte(this.value); });
  if (pip) pip.addEventListener("click", function () {
    new window.EyeDropper().open().then(function (r) { teinte(r.sRGBHex); }, function () { /* annulé */ });
  });
  $("mur-plus").addEventListener("click", function () { vue += 120; rendre(false); var c = g.children[vue - 120]; if (c) { var l = c.querySelector(".icone-nom a"); if (l) l.focus(); } });
  maj(false);
  if (voulu && mur.etat.fam >= 0) setTimeout(function () { $("mur").scrollIntoView({ behavior: "instant" }); }, 50);
}

/* Carte des empreintes (ACP) */
var carte = E.carte = { etoiles: 0, vue: null, icones: 0 };
function construireCarte() {
  var cv = $("carte"); if (!cv || !MOD.carte) return;
  var ctx = cv.getContext("2d"), info = D.querySelector(".carte-info"), W = 0, Hh = 0, vue = { s: 1, x: 0, y: 0 }, survol = null, glisse = null, pointeurs = {}, raf = 0, imgs = {};
  carte.etoiles = IC.length; carte.vue = vue;
  var X = IC.map(function (i) { return (i.x - 500) / 500; }), Y = IC.map(function (i) { return (i.y - 500) / 500; });
  function cadrer() { // boîte des points, marge 8 %
    var a = Math.min.apply(0, X), b = Math.max.apply(0, X), c = Math.min.apply(0, Y), d = Math.max.apply(0, Y);
    vue.x = -(a + b) / 2; vue.y = -(c + d) / 2; carte.base = vue.s = Math.min(W / (b - a), Hh / (d - c)) * 0.84 / Math.min(W, Hh) / 0.46 || 0.95;
  }
  function disque(x, y, r, c) { ctx.fillStyle = c; ctx.beginPath(); ctx.arc(x, y, r, 0, 6.2832); ctx.fill(); }
  function k0() { return Math.min(W, Hh) * 0.46 * vue.s; }
  function px(n) { return W / 2 + (X[n] + vue.x) * k0(); }
  function py(n) { return Hh / 2 - (Y[n] + vue.y) * k0(); }
  function taille() { var r = Math.min(devicePixelRatio || 1, 1.5); W = cv.clientWidth; Hh = cv.clientHeight; cv.width = W * r; cv.height = Hh * r; ctx.setTransform(r, 0, 0, r, 0, 0); demander(); }
  function demander() { if (!raf) raf = requestAnimationFrame(peindre); }
  function image(i) { var m = imgs[i.k]; if (!m) { m = imgs[i.k] = new Image(); m.onload = demander; m.src = S.src(i); } return m.complete && m.naturalWidth ? m : null; }
  function peindre() {
    raf = 0; ctx.fillStyle = "#0c0c0e"; ctx.fillRect(0, 0, W, Hh);
    var taille_ = Math.min(64, k0() * 0.075), visibles = [], n, x, y;
    for (n = 0; n < IC.length; n++) { x = px(n); y = py(n); if (x > -30 && y > -30 && x < W + 30 && y < Hh + 30) visibles.push(n); }
    var icones = taille_ >= 14 && visibles.length <= 900; carte.icones = 0;
    visibles.forEach(function (n) {
      var i = IC[n], x = px(n), y = py(n);
      if (icones) { var m = image(i); if (m) { var t = taille_; ctx.save(); ctx.beginPath(); ctx.arc(x, y, t / 2, 0, 6.2832); ctx.clip(); ctx.drawImage(m, x - t / 2, y - t * 0.4, t, t * 16 / 9); ctx.restore(); ctx.strokeStyle = i.c1; ctx.lineWidth = 2; ctx.beginPath(); ctx.arc(x, y, t / 2, 0, 6.2832); ctx.stroke(); carte.icones++; return; } } // de près : une lune peinte avec l'affiche
      disque(x, y, 6, "#f3efe880"); disque(x, y, 5, "#0c0c0e"); disque(x, y, 3.5, S.lumineux(i.vif)); // régolithe, nuit, couleur
    });
    var hl = survol;
    if (hl) { var p = [px(hl.k), py(hl.k)]; ctx.strokeStyle = "#e0965a"; ctx.lineWidth = 2; ctx.beginPath(); ctx.arc(p[0], p[1], Math.max(9, taille_ * 0.7), 0, 6.2832); ctx.stroke();
      ctx.globalAlpha = 0.7; hl.cousins.forEach(function (j) { ctx.beginPath(); ctx.moveTo(p[0], p[1]); ctx.lineTo(px(j), py(j)); ctx.stroke(); }); ctx.globalAlpha = 1; }
  }
  function proche(e) {
    var r = cv.getBoundingClientRect(), x = e.clientX - r.left, y = e.clientY - r.top, best = null, bd = 12;
    for (var n = 0; n < IC.length; n++) { var d = Math.hypot(px(n) - x, py(n) - y); if (d < bd) { bd = d; best = IC[n]; } }
    return best;
  }
  cv.addEventListener("pointerdown", function (e) { pointeurs[e.pointerId] = [e.clientX, e.clientY]; glisse = { x: e.clientX, y: e.clientY, bouge: 0 }; cv.setPointerCapture(e.pointerId); cv.classList.add("glisse"); });
  cv.addEventListener("pointermove", function (e) {
    var ids = Object.keys(pointeurs);
    if (ids.length === 2 && pointeurs[e.pointerId]) { // pincement
      var a = pointeurs[ids[0]], b = pointeurs[ids[1]], d0 = Math.hypot(a[0] - b[0], a[1] - b[1]); pointeurs[e.pointerId] = [e.clientX, e.clientY];
      var d1 = Math.hypot(pointeurs[ids[0]][0] - pointeurs[ids[1]][0], pointeurs[ids[0]][1] - pointeurs[ids[1]][1]); if (d0) zoomer(d1 / d0); return;
    }
    if (glisse && pointeurs[e.pointerId]) {
      var k = k0(); vue.x += (e.clientX - glisse.x) / k; vue.y -= (e.clientY - glisse.y) / k;
      glisse.bouge += Math.abs(e.clientX - glisse.x) + Math.abs(e.clientY - glisse.y); glisse.x = e.clientX; glisse.y = e.clientY; pointeurs[e.pointerId] = [e.clientX, e.clientY]; demander(); return;
    }
    var s = proche(e); if (s !== survol) { survol = s; cv.setAttribute("data-i", s ? s.k : ""); info.textContent = s ? s.nom + " ·\xa0n° " + s.num + " ·\xa0" + mmss(s.n) + " ·\xa0" + S.famille(s) : ""; if (s) { etat.son = s; majCouleurs(); } demander(); }
  });
  var tape = false;
  function fin(e) { delete pointeurs[e.pointerId]; cv.classList.remove("glisse"); tape = !!(glisse && glisse.bouge < 6 && e.type === "pointerup"); glisse = null; }
  cv.addEventListener("pointerup", fin); cv.addEventListener("pointercancel", fin);
  cv.addEventListener("click", function (e) { if (!tape) return; tape = false; var s = proche(e); if (s) S.naviguer(new URL(S.lien(s), location.href).href, s.c1, e.clientX, e.clientY); });
  cv.addEventListener("keydown", function (e) { if (e.key === "Enter" && survol) S.naviguer(new URL(S.lien(survol), location.href).href, survol.c1, innerWidth / 2, innerHeight / 2); });
  function zoomer(f) { vue.s = Math.max(carte.base * 0.6, Math.min(carte.base * 120, vue.s * f)); demander(); }
  cv.addEventListener("wheel", function (e) { e.preventDefault(); zoomer(e.deltaY < 0 ? 1.18 : 1 / 1.18); }, { passive: false });
  cv.addEventListener("keydown", function (e) {
    var pas = 0.1 / vue.s;
    if (e.key === "+" || e.key === "=") zoomer(1.25); else if (e.key === "-") zoomer(1 / 1.25);
    else if (/^Arrow/.test(e.key)) { e.preventDefault(); vue.x += e.key === "ArrowLeft" ? pas : e.key === "ArrowRight" ? -pas : 0; vue.y += e.key === "ArrowDown" ? pas : e.key === "ArrowUp" ? -pas : 0; demander(); }
  });
  $("carte-zoom-plus").addEventListener("click", function () { zoomer(1.5); });
  $("carte-zoom-moins").addEventListener("click", function () { zoomer(1 / 1.5); });
  $("carte-recentrer").addEventListener("click", function () { cadrer(); demander(); });
  addEventListener("resize", taille); taille(); cadrer(); demander();
  carte.ouvrir = function (k) { S.naviguer(new URL(S.lien(IC[k]), location.href).href, IC[k].c1, innerWidth / 2, innerHeight / 2); }; carte.peindre = peindre;
  carte.zoomer = function (f, x, y) { if (x != null) { vue.x = -x; vue.y = -y; } vue.s = carte.base * f; peindre(); };
  var boite = $("carte-liste-boite"), l = $("carte-liste");
  if (boite) boite.addEventListener("toggle", function () { // la même carte au clavier, construite à la demande par tranches
    if (!boite.open || l.childElementCount) return;
    (async function () {
      for (var f = 0; f < FAM.length; f++) {
        var ss = IC.filter(function (i) { return i.fam === f; }).sort(function (a, b) { return a.x - b.x; });
        var d = D.createElement("details");
        d.innerHTML = "<summary>" + esc(FAM[f][1]) + " (" + ss.length + ")</summary><ol>" + ss.map(function (i) { return "<li><a href=\"" + esc(S.lien(i)) + "\">n° " + i.num + " ·\xa0" + esc(i.nom) + "</a></li>"; }).join("") + "</ol>";
        l.appendChild(d); await cede();
      }
      carte.liste = true;
    })();
  });
}

/* Module signature « Calendrier des phases » (accueil) : 88 lunes ; la phase vient des données (ombre SVG écrite par generer.py),
   la sortie de la nuit au défilement est en CSS (animation-timeline: view(), décalage sibling-index()) ; sans elles, la phase est posée d'emblée. */
var calendrier = E.calendrier = { lunes: 0, phases: 0, defilement: false };
function construireCalendrier() {
  var c = $("calendrier"); if (!c || !MOD.calendrier) return;
  calendrier.lunes = c.querySelectorAll(".lune").length; calendrier.phases = c.querySelectorAll(".phase").length;
  calendrier.defilement = H.classList.contains("cap-defilement") && !!(window.CSS && CSS.supports("animation-timeline: view()"));
  c.addEventListener("pointerover", function (e) { // la lune survolée teinte la lumière du fond
    var l = e.target.closest && e.target.closest(".lune"), m = l && /clip-(\d+)/.exec(l.getAttribute("href"));
    if (m && IC[+m[1] - 1] !== etat.son) { etat.son = IC[+m[1] - 1]; majCouleurs(); }
  });
}

/* Module signature « Éclipse sonore » (fiche) : la lune est peinte avec l'image du clip qui joue ; l'ombre de la Terre suit le niveau
   du son, la couronne ses 16 bandes (spectre réel du son de l'image, 20 trames/s). À l'arrêt : l'affiche, à la phase du clip. */
var eclipse = E.eclipse = { images: 0, source: "affiche", niveau: 0, peindre: function () {} };
function construireEclipse() {
  var cv = $("eclipse"), v = $("video"); if (!cv || !v || !MOD.eclipse) return;
  var i = IC[+H.getAttribute("data-icone-page")], s = S.voix(i), ctx = cv.getContext("2d"), W = cv.width, img = new Image(), et = $("eclipse-etat"), btn = $("clip-jouer");
  var f = (i.k + 0.5) / IC.length, b = new Float32Array(16), raf = 0;
  img.onload = function () { eclipse.peindre(); }; img.src = S.src(i);
  function couvrir(src, sw, sh, cx, cy, r) { var k = Math.max(2 * r / sw, 2 * r / sh); ctx.drawImage(src, cx - sw * k / 2, cy - sh * k * 0.38, sw * k, sh * k); } // le visage est dans le haut de l'image
  eclipse.peindre = function () {
    var joue = !v.paused && !v.ended && spectre.audio === v, c = W / 2, r = W * 0.29, j;
    for (j = 0; j < 16; j++) b[j] = joue ? etat.bandes[j] : 0;
    var niv = joue ? etat.niveau : 0;
    ctx.clearRect(0, 0, W, W);
    var g = ctx.createRadialGradient(c, c, r * 0.9, c, c, r * 1.75); // halo
    g.addColorStop(0, "rgba(224,150,90," + (0.32 + niv * 0.6).toFixed(2) + ")"); g.addColorStop(1, "rgba(224,150,90,0)");
    ctx.fillStyle = g; ctx.fillRect(0, 0, W, W);
    ctx.save(); ctx.translate(c, c); // couronne : 32 rayons, deux fois les 16 bandes (symétrie)
    for (j = 0; j < 32; j++) {
      var a = j / 32 * 6.2832 - Math.PI / 2, v0 = b[j < 16 ? j : 31 - j], l = r * (1.06 + 0.1 + v0 * 0.62), w = 0.07;
      ctx.beginPath(); ctx.moveTo(Math.cos(a - w) * r * 1.02, Math.sin(a - w) * r * 1.02); ctx.lineTo(Math.cos(a) * l, Math.sin(a) * l); ctx.lineTo(Math.cos(a + w) * r * 1.02, Math.sin(a + w) * r * 1.02);
      ctx.fillStyle = j % 2 ? "rgba(243,239,232,.55)" : "rgba(224,150,90,.8)"; ctx.fill();
    }
    ctx.restore();
    ctx.save(); ctx.beginPath(); ctx.arc(c, c, r, 0, 6.2832); ctx.clip(); ctx.fillStyle = "#2f3137"; ctx.fillRect(0, 0, W, W);
    if (v.readyState >= 2 && (joue || v.currentTime > 0)) { couvrir(v, v.videoWidth, v.videoHeight, c, c, r); eclipse.source = "video"; }
    else if (img.complete && img.naturalWidth) { couvrir(img, img.naturalWidth, img.naturalHeight, c, c, r); eclipse.source = "affiche"; }
    var d = joue ? r * 2.1 * Math.min(1, 0.2 + niv * 3) : r * 2.1 * (1 - Math.abs(2 * f - 1)); // l'ombre de la Terre : à l'arrêt, la phase du clip
    ctx.fillStyle = "rgba(12,12,14,.84)"; ctx.beginPath(); ctx.arc(f < 0.5 || joue ? c - d : c + d, c, r * 1.03, 0, 6.2832); ctx.fill();
    ctx.restore();
    ctx.lineWidth = 3; ctx.strokeStyle = "#e0965a"; ctx.beginPath(); ctx.arc(c, c, r + 1.5, 0, 6.2832); ctx.stroke();
    eclipse.images++; eclipse.niveau = niv;
  };
  function boucle() { eclipse.peindre(); raf = !v.paused && !v.ended ? requestAnimationFrame(boucle) : 0; }
  function lire() { var pr = v.play(); if (pr && pr.catch) pr.catch(function () { S.toast("Lecture impossible : clip n° " + i.num); }); }
  v.addEventListener("play", function () { arreterTout(v); suivre(v, s); et.textContent = "en direct sur le son du clip"; btn.textContent = "❚❚ Pause"; if (!raf) raf = requestAnimationFrame(boucle); });
  ["pause", "ended"].forEach(function (ev) { v.addEventListener(ev, function () { et.textContent = ev === "ended" ? "clip terminé" : "en pause"; btn.textContent = "▶ Lire le clip"; eclipse.peindre(); }); });
  v.addEventListener("seeked", function () { eclipse.peindre(); });
  btn.addEventListener("click", function () { if (v.paused) lire(); else v.pause(); });
  D.querySelectorAll(".chrono-pose").forEach(function (p) { // le sillage de la fiche : sauter à l'instant
    p.addEventListener("click", function () { var t = +p.getAttribute("data-t"); sillage.poses++; var go = function () { v.currentTime = t; lire(); }; if (v.readyState >= 1) go(); else { v.preload = "metadata"; v.addEventListener("loadedmetadata", go, { once: true }); v.load(); } });
  });
  eclipse.peindre();
}

/* Module signature « Sillage temporel » : sur une affiche, le pointeur (ou ← → au clavier) fait défiler les 10 instants de la planche */
var sillage = E.sillage = { survols: 0, poses: 0, image: -1 };
function construireSillage() {
  if (!MOD.sillage) return;
  function poser(fig, k) {
    var i = IC[+fig.getAttribute("data-sillage")]; if (!i) return;
    if (!fig._planche) { // l'affiche reste visible tant que la planche n'est pas chargée (jamais de case noire)
      var im = new Image(); fig._planche = im; im.onload = function () { fig._pret = 1; if (fig._k != null) poser(fig, fig._k); };
      im.src = S.src({ rel: i.planche }); fig.style.setProperty("--planche", "url(\"" + im.src + "\")");
    }
    k = Math.max(0, Math.min(9, k)); fig._k = k; sillage.image = k;
    fig.classList.toggle("sillage", !!fig._pret); fig.style.setProperty("--k", k);
    var t = fig.querySelector(".sillage-temps"); if (t) t.textContent = mmss((k + 0.5) / 10 * i.n);
  }
  function quitter(fig) { fig.classList.remove("sillage"); fig._k = null; }
  D.addEventListener("pointermove", function (e) {
    var fig = e.target.closest && e.target.closest("[data-sillage]"); if (!fig || e.pointerType === "touch") return;
    var r = fig.getBoundingClientRect(), k = Math.floor((e.clientX - r.left) / r.width * 10);
    if (fig._k !== k) { if (fig._k == null) sillage.survols++; poser(fig, k); }
  }, { passive: true });
  D.addEventListener("pointerout", function (e) { var fig = e.target.closest && e.target.closest("[data-sillage]"); if (fig && !fig.contains(e.relatedTarget)) quitter(fig); });
  D.addEventListener("keydown", function (e) {
    var fig = e.target.closest && e.target.closest("[data-sillage]"); if (!fig || !/^Arrow(Left|Right)$/.test(e.key)) return;
    e.preventDefault(); poser(fig, (fig._k == null ? -1 : fig._k) + (e.key === "ArrowRight" ? 1 : -1));
  });
  D.addEventListener("focusout", function (e) { var fig = e.target.closest && e.target.closest("[data-sillage]"); if (fig) quitter(fig); });
}

/* Vidéos à la suite : un lecteur, les 88 clips enchaînés (ordre du calendrier ou hasard) */
var suite = E.suite = { indice: -1, lus: 0, aleatoire: false, boucle: true };
function construireSuite() {
  var v = $("suite-video"); if (!v || !MOD.suite) return;
  var liste = $("suite-liste"), btns = [].slice.call(liste.querySelectorAll("button[data-n]")), titre = $("suite-titre"), jouer = $("suite-jouer"), k = 0;
  var m = /^#n(\d+)$/.exec(location.hash); if (m) k = Math.max(0, Math.min(IC.length - 1, +m[1] - 1));
  function lire() { var pr = v.play(); if (pr && pr.catch) pr.catch(function () { /* lecture automatique refusée : le bouton reste là */ }); }
  function charger(n, auto) {
    k = (n + IC.length) % IC.length; suite.indice = k; var i = IC[k];
    v.src = S.src({ rel: i.video }); v.poster = S.src(i);
    titre.textContent = "n° " + i.num + " ·\xa0" + i.nom + " ·\xa0" + mmss(i.n);
    btns.forEach(function (b, j) { b.setAttribute("aria-current", j === k ? "true" : "false"); });
    if (btns[k]) btns[k].scrollIntoView({ block: "nearest", behavior: "instant" });
    etat.son = i; majCouleurs(); history.replaceState(null, "", "#n" + i.num);
    if (auto) lire();
  }
  function suivant(sens, auto) { charger(suite.aleatoire && sens > 0 ? Math.floor(Math.random() * IC.length) : k + sens, auto !== false); }
  suite.suivant = suivant; suite.charger = charger;
  v.addEventListener("ended", function () { suite.lus++; if (!suite.boucle && !suite.aleatoire && k === IC.length - 1) return; suivant(1); });
  v.addEventListener("play", function () { arreterTout(v); suivre(v, S.voix(IC[k])); jouer.textContent = "❚❚ Pause"; });
  v.addEventListener("pause", function () { jouer.textContent = "▶ Lecture"; });
  jouer.addEventListener("click", function () { if (v.paused) lire(); else v.pause(); });
  $("suite-prec").addEventListener("click", function () { suivant(-1); });
  $("suite-suiv").addEventListener("click", function () { suivant(1); });
  [["suite-alea", "aleatoire"], ["suite-boucle", "boucle"]].forEach(function (t) {
    $(t[0]).addEventListener("click", function () { suite[t[1]] = !suite[t[1]]; this.setAttribute("aria-pressed", String(suite[t[1]])); });
  });
  liste.addEventListener("click", function (e) { var b = e.target.closest("[data-n]"); if (b) charger(+b.getAttribute("data-n"), true); });
  D.addEventListener("keydown", function (e) {
    if (D.querySelector("dialog[open]") || (e.target.matches && e.target.matches("input, textarea, select, video, [role=slider]"))) return;
    if (e.key === "ArrowRight" || e.key === "ArrowLeft") { e.preventDefault(); suivant(e.key === "ArrowRight" ? 1 : -1); }
    else if (e.key === " " && !(e.target.matches && e.target.matches("button, a"))) { e.preventDefault(); jouer.click(); }
  });
  charger(k, false);
}

/* Spectacle : dérive de voisin en voisin, 7 s chacun */
var spectacle = E.spectacle = { ouvert: false, vues: 0, ouvrir: ouvrirSpectacle };
var sp = null, spTimer = 0, spI = null, spPause = false, verrou = null;
function ouvrirSpectacle(depuis) {
  if (!MOD.spectacle) return;
  if (!sp) {
    sp = S.dialogue("spectacle", "sp-titre", "<div class=\"sp-scene\"><img class=\"sp-a\" alt=\"\"><img class=\"sp-b\" alt=\"\"><div class=\"sp-legende\"><h2 id=\"sp-titre\"></h2><p></p></div>" +
      "<div class=\"sp-commandes\">" + mini("data-sp=\"-1\" aria-label=\"Précédente\"", "←") + mini("data-sp=\"pause\" aria-pressed=\"false\"", "❚❚ Pause") + mini("data-sp=\"1\" aria-label=\"Suivante\"", "→") + mini("", "✕ Fermer", "mini dlg-fermer") + "</div></div>", "spectacle");
    sp.addEventListener("click", function (e) { var b = e.target.closest("[data-sp]"); if (!b) return; var v = b.getAttribute("data-sp"); if (v === "pause") { spPause = !spPause; b.setAttribute("aria-pressed", String(spPause)); b.textContent = spPause ? "▶ Reprendre" : "❚❚ Pause"; programmer(); } else suivante(+v); });
    sp.addEventListener("keydown", function (e) { if (e.key === "ArrowRight" || e.key === "ArrowLeft") { e.preventDefault(); suivante(e.key === "ArrowRight" ? 1 : -1); } else if (e.key === " " && !e.target.closest(".dlg-fermer")) { e.preventDefault(); sp.querySelector("[data-sp=pause]").click(); } });
    sp.addEventListener("ferme", function () { spectacle.ouvert = false; clearTimeout(spTimer); if (verrou) { verrou.release().catch(function () {}); verrou = null; } if (D.fullscreenElement) D.exitFullscreen().catch(function () {}); etat.plaque = null; majCouleurs(); });
    D.addEventListener("fullscreenchange", function () { var f = spectacle.pleinEcran = D.fullscreenElement === scene; if (f && !sp.open) D.exitFullscreen().then(sp._rendre, function () {}); else if (!f && sp.open && !(D.activeElement && D.activeElement.closest("dialog[open]:not(#spectacle)"))) sp.close(); }); // un seul Échap ferme tout
  }
  spectacle.ouvert = true; spI = null; S.ouvrirDlg(sp, depuis || D.activeElement);
  var scene = sp.querySelector(".sp-scene"); // la norme interdit le plein écran sur <dialog>
  try { if (scene.requestFullscreen && !reduit()) scene.requestFullscreen().catch(function () {}); } catch (e) { /* plein écran refusé : le dialogue occupe déjà l'écran */ }
  if (navigator.wakeLock) navigator.wakeLock.request("screen").then(function (v) { verrou = v; }, function () { /* refusé */ });
  suivante(1);
}
var spHist = [];
function suivante(sens) {
  var i;
  if (sens < 0 && spHist.length > 1) { spHist.pop(); i = spHist.pop(); }
  else if (spI && Math.random() < 0.75) { i = IC[spI.cousins[Math.floor(Math.random() * spI.cousins.length)]]; if (spHist.indexOf(i) >= 0) i = remarquable(); } // dérive par ressemblance
  else i = remarquable();
  spI = i; spHist.push(i); if (spHist.length > 50) spHist.shift();
  var cur = sp.querySelector(".sp-scene img.vue"), nxt = sp.querySelector(".sp-scene img:not(.vue)"), z = 1;
  nxt.src = S.src(i); nxt.width = i.w * z; nxt.height = i.h * z; nxt.alt = i.nom;
  nxt.style.setProperty("--dx", (Math.random() * 30 - 15).toFixed(0) + "px"); nxt.style.setProperty("--dy", (Math.random() * 20 - 10).toFixed(0) + "px");
  nxt.classList.add("vue"); if (cur) cur.classList.remove("vue");
  sp.querySelector("#sp-titre").textContent = i.nom;
  sp.querySelector(".sp-legende p").textContent = "n° " + i.num + " ·\xa0" + S.strate(i) + " ·\xa0" + S.famille(i) + " ·\xa0" + mmss(i.n) + " ·\xa0" + i.scene;
  sp.style.setProperty("--c1", i.c1); sp.style.setProperty("--c2", i.c2);
  etat.plaque = i; etat.son = i; majCouleurs(); spectacle.vues++;
  programmer();
}
function programmer() { clearTimeout(spTimer); if (!spPause && spectacle.ouvert) spTimer = setTimeout(function () { suivante(1); }, 7000); }

/* Salle d'écoute */
function salleEcoute() {
  D.querySelectorAll(".piste canvas").forEach(function (cv) { var s = S.son(cv.closest("[data-son]").getAttribute("data-son")); if (s) S.rosaceSon(cv, s); });
  D.querySelectorAll(".onde[data-pics]").forEach(onde);
  D.querySelectorAll(".piste audio").forEach(function (a) {
    var p = a.closest(".piste"), s = S.son(a.getAttribute("data-son"));
    var b = p.querySelector(".piste-jouer"), tps = p.querySelector(".piste-temps"), nom = b ? b.getAttribute("aria-label").replace(/^Écouter /, "") : "";
    var lancer = function () { var pr = a.play(); if (pr && pr.catch) pr.catch(function () { S.toast("Lecture impossible : " + s.nom); }); };
    a.addEventListener("play", function () { arreterTout(a); p.classList.add("joue"); suivre(a, s); if (b) { b.firstChild.textContent = "❚❚"; b.setAttribute("aria-label", "Pause " + nom); } });
    ["pause", "ended"].forEach(function (ev) { a.addEventListener(ev, function () { p.classList.remove("joue"); S.rosaceSon(p.querySelector("canvas"), s); if (b) { b.firstChild.textContent = "▶"; b.setAttribute("aria-label", "Écouter " + nom); } }); });
    if (b) b.addEventListener("click", function () { if (a.paused) lancer(); else a.pause(); });
    var o = p.querySelector(".onde-cliquable"); o.setAttribute("data-son", s.id);
    function allerA(f) { // position en fraction du morceau ; la durée arrive avec les métadonnées
      var go = function () { a.currentTime = Math.max(0, Math.min(1, f)) * a.duration; lancer(); };
      if (a.duration) go(); else { a.preload = "metadata"; a.addEventListener("loadedmetadata", go, { once: true }); a.load(); }
    }
    o.addEventListener("click", function (e) { var r = o.getBoundingClientRect(); allerA((e.clientX - r.left) / r.width); });
    o.addEventListener("keydown", function (e) { if (!/^Arrow(Left|Right)$/.test(e.key)) return; e.preventDefault(); var d = a.duration || s.d; allerA((a.currentTime + (e.key === "ArrowRight" ? 5 : -5)) / d); });
    a.addEventListener("timeupdate", function () {
      if (!a.duration) return;
      o.style.setProperty("--prog", (a.currentTime / a.duration).toFixed(4)); o.setAttribute("aria-valuenow", Math.round(a.currentTime / a.duration * 100));
      if (tps) tps.textContent = mmss(a.currentTime) + " / " + mmss(a.duration);
    });
  });
}

/* Vitrail du jour (change chaque jour sans régénérer) */
function duJour() {
  var z = $("icone-du-jour"); if (!z || !MOD.du_jour) return;
  var j0 = new Date(new Date().getFullYear(), 0, 0), k = Math.floor((new Date() - j0) / 864e5) % REM.length, i = IC[REM[k]];
  z.innerHTML = carteIcone(i, 0).replace("id=\"" + i.id + "\"", "id=\"jour-" + i.id + "\"") + "<p class=\"intro\" id=\"jour-desc\">" + esc(decrire(i)) + "</p>";
  E.duJour = { id: i.id, indice: k };
}

/* Héros : un clip dans le hublot lunaire, toutes les 9 s */
var plaqueE = E.plaque = { icone: null, changements: 0 };
function blocHero() {
  var z = $("zone-plaque"), img = $("hero-icone"); if (!z || !img) return;
  var etq = D.querySelector(".bloc-etiquette");
  function suivant() {
    var i = remarquable(); etat.plaque = i; plaqueE.icone = i.id; plaqueE.changements++;
    img.hidden = false; img.src = S.src(i);
    img.classList.remove("lever"); void img.offsetWidth; if (!reduit()) img.classList.add("lever");
    if (etq) etq.textContent = "n° " + i.num + " ·\xa0«\xa0" + i.nom + "\xa0» ·\xa0" + mmss(i.n); majCouleurs();
  }
  suivant(); if (!reduit()) setInterval(function () { if (!D.hidden && !etat.veille) suivant(); }, 9000);
}

/* Caméléon : les couleurs du clip au centre de l'écran */
function cameleon() {
  var t = 0;
  function centre() {
    t = 0; var best = null, bd = 1e9, cy = innerHeight / 2;
    D.querySelectorAll("main .icone[data-i], main .piste[data-son]").forEach(function (e) { var r = e.getBoundingClientRect(); if (r.bottom < 0 || r.top > innerHeight) return; var d = Math.abs(r.top + r.height / 2 - cy); if (d < bd) { bd = d; best = e; } });
    var hero = $("zone-plaque"), rh = hero && hero.getBoundingClientRect();
    if (PAGE === "fiche" || PAGE === "suite") return majCouleurs();
    etat.son = rh && rh.bottom > cy * 0.6 ? null : best ? (best.hasAttribute("data-i") ? IC[+best.getAttribute("data-i")] : S.son(best.getAttribute("data-son"))) : null;
    majCouleurs();
  }
  addEventListener("scroll", function () { if (!t) t = setTimeout(centre, 250); }, { passive: true });
  centre();
}

/* Révélations, compteurs, barre de lecture (repli), décodage */
function revelations() {
  var cibles = D.querySelectorAll(".revele"), vu = function (c) { c.classList.add("vu"); };
  if (!CAP.defilement || !H.classList.contains("cap-defilement")) {
    if (!("IntersectionObserver" in window) || reduit()) cibles.forEach(vu);
    else {
      H.classList.add("js-revele");
      var io = new IntersectionObserver(function (es) { es.forEach(function (e) { if (e.isIntersecting) { vu(e.target); io.unobserve(e.target); } }); }, { threshold: 0.08 });
      cibles.forEach(function (c) { io.observe(c); });
    }
    var barre = $("barre-lecture"), raf = 0;
    if (barre && !(window.CSS && CSS.supports("animation-timeline: scroll()"))) addEventListener("scroll", function () { if (!raf) raf = requestAnimationFrame(function () { raf = 0; var h = D.documentElement.scrollHeight - innerHeight; barre.style.setProperty("--p", h > 0 ? (scrollY / h).toFixed(4) : 0); }); }, { passive: true });
  } else cibles.forEach(vu);
  var cpt = D.querySelectorAll("[data-compte]");
  if (!reduit() && "IntersectionObserver" in window) {
    var io2 = new IntersectionObserver(function (es) {
      es.forEach(function (e) {
        if (!e.isIntersecting) return; io2.unobserve(e.target);
        var el = e.target, fin = +el.getAttribute("data-compte"), t0 = performance.now();
        (function pas(t) { var u = Math.min(1, (t - t0) / 1100), v = Math.round(fin * (1 - Math.pow(1 - u, 3))); el.textContent = v.toLocaleString("fr-FR"); if (u < 1) requestAnimationFrame(pas); })(t0);
      });
    });
    cpt.forEach(function (c) { io2.observe(c); });
  } else cpt.forEach(function (c) { c.textContent = (+c.getAttribute("data-compte")).toLocaleString("fr-FR"); });
  var lettres = D.querySelectorAll(".titre-cinetique .l").length;
  E.decodage = { fini: reduit(), duree: lettres * 45 + 900 };
  setTimeout(function () { E.decodage.fini = true; }, reduit() ? 0 : lettres * 45 + 950);
}

/* Allumage « lever de lune », une fois par session */
E.allumage = { joue: false, vu: false };
function allumage() {
  if (PAGE !== "accueil" || !MOD.allumage || reduit()) return;
  var deja = null; try { deja = sessionStorage.getItem("allumage"); sessionStorage.setItem("allumage", "1"); } catch (e) { deja = "1"; }
  if (deja) return;
  var nb = IC.length;
  var a = D.createElement("div"); a.id = "allumage"; a.setAttribute("aria-hidden", "true"); a.innerHTML = "<i class=\"al-lune\"></i><p>LUNAISON ·\xa0<span>0</span> / " + nb + " LUNES</p>";
  D.body.appendChild(a); E.allumage.joue = true; E.allumage.vu = true;
  var spn = a.querySelector("span"), t0 = performance.now();
  function fin() { if (!a.isConnected) return; a.remove(); E.allumage.joue = false; D.removeEventListener("keydown", fin); D.removeEventListener("pointerdown", fin); }
  (function pas(t) { var u = Math.min(1, (t - t0) / 850); spn.textContent = Math.round(nb * u); if (u < 1 && a.isConnected) requestAnimationFrame(pas); })(t0);
  setTimeout(fin, 1300); D.addEventListener("keydown", fin); D.addEventListener("pointerdown", fin);
  E.allumage.finir = fin;
}

/* Veille « nocturne » (75 s sans action) */
var veille = E.veille = { active: false };
function initVeille() {
  if (PAGE !== "accueil" || !MOD.veille) return; // sans veille.lancer, la commande « veille » ramène à l'accueil
  var minut = 0, tour = 0, bulles = null, avant = null, i0 = 0;
  function armer() { clearTimeout(minut); if (!reduit()) minut = setTimeout(function () { if (!D.hidden && !D.querySelector("dialog[open]") && !(D.activeElement && D.activeElement.matches("input, textarea, select"))) lancer(); else armer(); }, 75000); }
  function lancer() {
    if (veille.active || reduit()) return;
    veille.active = true; etat.veille = 1; avant = { y: scrollY, amb: S.ambianceActive() }; H.classList.add("veille");
    bulles = D.createElement("div"); bulles.id = "veille-bulles"; bulles.setAttribute("aria-hidden", "true");
    for (var n = 0; n < 18; n++) { var i = remarquable(); bulles.innerHTML += "<img src=\"" + esc(S.src(i)) + "\" alt=\"\" style=\"--x:" + (Math.random() * 94).toFixed(1) + "vw;--t:" + (14 + Math.random() * 16).toFixed(1) + "s;--d:-" + (Math.random() * 20).toFixed(1) + "s;--z:" + (0.5 + Math.random()).toFixed(2) + "\">"; }
    D.body.appendChild(bulles);
    var A = window.AMBIANCES;
    function pas() {
      var i = remarquable(); etat.plaque = i; majCouleurs();
      if (A && A.ordre.length) window.appliquerAmbiance(A.ordre[i0++ % A.ordre.length], avant.amb[1]);
      D.dispatchEvent(new CustomEvent("ambiance"));
    }
    pas(); tour = setInterval(pas, 7000);
    setTimeout(function () { ["mousemove", "keydown", "pointerdown", "touchstart", "wheel"].forEach(function (ev) { D.addEventListener(ev, arreter, { once: true, capture: true }); }); }, 300);
  }
  // le geste du réveil n'agit pas sur la page cachée (une souris bouge avant le clic)
  var reveil = -1e9, appui = 0;
  addEventListener("pointerdown", function (x) { appui = x.timeStamp; }, true);
  ["mousedown", "click", "auxclick"].forEach(function (n) { addEventListener(n, function (x) { if (x.detail && appui - reveil < 400) { x.preventDefault(); x.stopImmediatePropagation(); } }, true); });
  function arreter(e) {
    if (!veille.active) return;
    if (e && (e.key === "Enter" || e.key === " ")) {
      var stop = function (x) { if (x === e || x.repeat) { x.preventDefault(); x.stopPropagation(); } }; stop(e); // touche tenue : ses répétitions aussi
      addEventListener("keydown", stop, true); addEventListener("keyup", function () { removeEventListener("keydown", stop, true); }, { once: true, capture: true });
    }
    else if (e) reveil = e.timeStamp;
    veille.active = false; etat.veille = 0; clearInterval(tour); H.classList.remove("veille"); if (bulles) bulles.remove();
    window.appliquerAmbiance(avant.amb[0], avant.amb[1]); D.dispatchEvent(new CustomEvent("ambiance"));
    scrollTo({ top: avant.y, behavior: "instant" }); armer();
  }
  veille.lancer = lancer; veille.arreter = arreter;
  addEventListener("storage", function (e) { if (veille.active && /^(ambiance|mode|cameleon)$/.test(e.key)) avant.amb = S.ambianceActive(); }); // changé dans une autre fenêtre
  ["mousemove", "keydown", "pointerdown", "scroll", "touchstart"].forEach(function (ev) { addEventListener(ev, function () { if (!veille.active) armer(); }, { passive: true }); });
  armer();
}

/* Garde-fou de fluidité (paliers P0 → P3, hystérésis) */
var gardeFou = { palier: 0, ips: 60, simule: null, actif: S.lire("garde-fou") !== "non" };
E.simuler = function (ips) { gardeFou.simule = ips; };
Object.defineProperty(E, "palier", { get: function () { return gardeFou.palier; } });
E.gardeFou = gardeFou;
function poserPalier(p) {
  gardeFou.palier = p;
  H.classList.toggle("palier-1", p === 1); H.classList.toggle("palier-2", p >= 2); H.classList.toggle("effets-reduits", p >= 3);
  D.dispatchEvent(new CustomEvent("palier", { detail: p }));
}
function surveiller() {
  if (!gardeFou.actif) return;
  if ((navigator.hardwareConcurrency && navigator.hardwareConcurrency <= 4) || (navigator.deviceMemory && navigator.deviceMemory <= 4)) poserPalier(2);
  var images = [], haut = 0, bas = 0;
  (function boucle(t) {
    if (!D.hidden) {
      images.push(t); while (images.length && t - images[0] > 2000) images.shift();
      var ips = gardeFou.simule != null ? gardeFou.simule : images.length > 10 ? (images.length - 1) / ((t - images[0]) / 1000) : 60;
      gardeFou.ips = ips;
      if (images.length > 20 || gardeFou.simule != null) {
        if (ips < 50) { haut = 0; if (!bas) bas = t; if (t - bas > 2000 && gardeFou.palier < 3) { poserPalier(gardeFou.palier + 1); images = []; bas = t; } } // 2 s sous 50 i/s
        else if (ips > 58) { bas = 0; if (!haut) haut = t; if (t - haut > 6000 && gardeFou.palier > 0) { poserPalier(gardeFou.palier - 1); haut = 0; } }
        else haut = bas = 0;
      }
    }
    requestAnimationFrame(boucle);
  })(performance.now());
}

function init() {
  revelations(); allumage(); surveiller();
  blocHero(); duJour(); construireMur(); construireCarte(); construireCalendrier(); construireEclipse(); construireSillage(); construireSuite(); salleEcoute(); initVeille(); cameleon(); lireDistant();
  var page = H.getAttribute("data-icone-page"); if (page && !etat.son) { etat.son = IC[+page]; majCouleurs(); }
}
if (D.readyState === "loading") D.addEventListener("DOMContentLoaded", init); else init();
})();
