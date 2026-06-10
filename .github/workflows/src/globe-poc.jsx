/**
 * AI Transition Explorer — Globe & Journey Prototype
 * 
 * Content is separated into journey-data.js (auto-generated from spreadsheet).
 * This file contains only rendering, interaction, and calculation logic.
 * 
 * To update content: edit ai-transition-content.xlsx → run build pipeline → redeploy.
 */

import React, { useRef, useEffect, useState, useCallback } from 'react';
import * as THREE from 'three';
import DATA from './journey-data';

// ─── TopoJSON decoder ───
function decodeTopology(t){const{transform:x,arcs:r}=t;const sx=x.scale[0],sy=x.scale[1],tx=x.translate[0],ty=x.translate[1];return r.map(a=>{let x=0,y=0;return a.map(([dx,dy])=>{x+=dx;y+=dy;return[x*sx+tx,y*sy+ty]})});}
function arcToCoords(a,i){if(i>=0)return a[i].slice();return a[~i].slice().reverse();}
function ringFromArcs(a,indices){let c=[];indices.forEach(i=>{const r=arcToCoords(a,i);if(c.length>0)r.shift();c=c.concat(r)});return c;}
function extractPolygons(topo){const arcs=decodeTopology(topo);const p=[];const land=topo.objects.land;(land.type==='GeometryCollection'?land.geometries:[land]).forEach(g=>{if(g.type==='Polygon')g.arcs.forEach((r,i)=>p.push({ring:ringFromArcs(arcs,r),isHole:i>0}));else if(g.type==='MultiPolygon')g.arcs.forEach(poly=>poly.forEach((r,i)=>p.push({ring:ringFromArcs(arcs,r),isHole:i>0})))});return p;}
function pointInRing(lng,lat,r){let ins=false;for(let i=0,j=r.length-1;i<r.length;j=i++){const xi=r[i][0],yi=r[i][1],xj=r[j][0],yj=r[j][1];if(((yi>lat)!==(yj>lat))&&(lng<(xj-xi)*(lat-yi)/(yj-yi)+xi))ins=!ins;}return ins;}
function isLand(lng,lat,polys){let l=false;for(const{ring,isHole}of polys){if(pointInRing(lng,lat,ring)){l=isHole?false:true;}}return l;}
function genDots(polys,ls=1.0,bs=1.8){const pts=[];for(let lat=-60;lat<=84;lat+=ls){const cl=Math.cos(lat*Math.PI/180);const lngs=Math.max(bs,bs/Math.max(cl,0.15));for(let lng=-180;lng<180;lng+=lngs)if(isLand(lng,lat,polys))pts.push([lat,lng]);}return pts;}
function ll2v(lat,lng,r){const p=(90-lat)*Math.PI/180,t=(lng+180)*Math.PI/180;return new THREE.Vector3(-(r*Math.sin(p)*Math.cos(t)),r*Math.cos(p),r*Math.sin(p)*Math.sin(t));}
function rgbStr(a){return`rgb(${Math.round(a[0]*255)},${Math.round(a[1]*255)},${Math.round(a[2]*255)})`;}

// ═══ Rendering Config (not content — stays in code) ═══

const CONNECTIONS=[['japan','us'],['japan','china'],['japan','australia'],['us','germany'],['us','china'],['us','australia'],['germany','china'],['germany','japan'],['china','australia'],['australia','germany']];

const TEMPORAL={
  2036:{label:'2036',subtitle:'THE INTELLIGENCE REVOLUTION',globeColor:[0.027,0.055,0.102],dotColor:[0.10,0.48,0.38],dotBright:[0.18,0.83,0.66],arcColor:[0.10,0.54,0.43],markerColor:[0.18,0.83,0.66],glowColor:[0.05,0.58,0.53],glowIntensity:0.10,ringColor:[0.10,0.54,0.43],ringOpacity:0.18,satCount:35,satSpeed:0.3,description:'Deep displacement. The world rewires.',employment:'43%'},
  2046:{label:'2046',subtitle:'LIVING WITH GREATER INTELLIGENCE',globeColor:[0.024,0.039,0.086],dotColor:[0.08,0.35,0.55],dotBright:[0.22,0.74,0.97],arcColor:[0.15,0.39,0.92],markerColor:[0.22,0.74,0.97],glowColor:[0.15,0.39,0.92],glowIntensity:0.12,ringColor:[0.15,0.39,0.92],ringOpacity:0.15,satCount:100,satSpeed:0.5,description:'Post-transition economy. Early AGI. New social contracts.',employment:'22%'},
  2066:{label:'2066',subtitle:'WHAT IS HUMAN LIFE FOR?',globeColor:[0.020,0.027,0.078],dotColor:[0.32,0.16,0.58],dotBright:[0.65,0.55,0.98],arcColor:[0.49,0.23,0.93],markerColor:[0.65,0.55,0.98],glowColor:[0.49,0.23,0.93],glowIntensity:0.14,ringColor:[0.49,0.23,0.93],ringOpacity:0.12,satCount:250,satSpeed:0.8,description:'Post-AGI. 20+ years of cohabitation. Work is a choice.',employment:'8%'},
};

// ═══ Content accessors (read from DATA module) ═══

const COUNTRIES = DATA.countries;
const THEMES = DATA.themes;

function getBriefing(country, era) {
  return DATA.briefings?.[country]?.[String(era)] || '';
}

function getNodes(country, era) {
  return DATA.nodes?.[country]?.[String(era)] || [];
}

function getOption(node, letter) {
  return node?.options?.[letter] || { label: '', description: '', consequence: '' };
}

// ═══ Outcome Calculation Engine ═══

function calcOutcome(country, decisions) {
  const scores = {};
  DATA.outcomes.forEach(o => { scores[o.id] = DATA.baseScores?.[country]?.[o.id] || 0; });

  const countryWeights = DATA.weights?.[country] || [];
  decisions.forEach((ch, ni) => {
    const ci = 'ABCD'.indexOf(ch);
    const w = countryWeights?.[ni]?.[ci];
    if (w) Object.entries(w).forEach(([k, v]) => { scores[k] = (scores[k] || 0) + v; });
  });

  const ranked = DATA.outcomes
    .map(o => ({ ...o, score: scores[o.id] || 0 }))
    .sort((a, b) => b.score - a.score);

  const w = ranked[0], ru = ranked[1];
  return {
    winner: w,
    runnerUp: ru,
    confidence: w.score > 0 ? Math.round(((w.score - ru.score) / w.score) * 100) : 0,
    ranked: ranked.slice(0, 5),
  };
}

// ═══ Main Component ═══

const GlobeExplorer = () => {
  const mountRef = useRef(null), rendererRef = useRef(null), cameraRef = useRef(null), globeGroupRef = useRef(null), frameRef = useRef(null);
  const mouseRef = useRef({ down: false, x: 0, y: 0, sx: 0, sy: 0 });
  const rotRef = useRef({ x: 0.3, y: -0.5, tx: 0.3, ty: -0.5, auto: true });
  const matsRef = useRef({}), satsRef = useRef([]), markersRef = useRef([]);

  const [era, setEra] = useState(2036);
  const [selCountry, setSelCountry] = useState(null);
  const [loaded, setLoaded] = useState(false);
  const [loadingStatus, setLoadingStatus] = useState('Loading geography...');

  // Journey state
  const [jActive, setJActive] = useState(false);
  const [jPhase, setJPhase] = useState('briefing');
  const [cNode, setCNode] = useState(0);
  const [decs, setDecs] = useState([]);
  const [lastCh, setLastCh] = useState(null);
  const [outcome, setOutcome] = useState(null);

  const cfg = TEMPORAL[era];
  const accent = rgbStr(cfg.markerColor);
  const accentDim = rgbStr(cfg.dotColor);
  const cData = selCountry ? COUNTRIES[selCountry] : null;
  const nodes = selCountry ? getNodes(selCountry, 2036) : [];

  // Journey actions
  const startJ = useCallback(() => { setJActive(true); setJPhase('briefing'); setCNode(0); setDecs([]); setLastCh(null); setOutcome(null); }, []);
  const makeChoice = useCallback(ch => { setLastCh(ch); setJPhase('interstitial'); }, []);
  const advance = useCallback(() => {
    const nd = [...decs, lastCh]; setDecs(nd);
    if (cNode < 8) { setCNode(cNode + 1); setJPhase('node'); setLastCh(null); }
    else { setOutcome(calcOutcome(selCountry, nd)); setJPhase('outcome'); }
  }, [decs, lastCh, cNode, selCountry]);
  const exitJ = useCallback(() => { setJActive(false); setJPhase('briefing'); setCNode(0); setDecs([]); setLastCh(null); setOutcome(null); }, []);

  // ─── Three.js Setup ───
  useEffect(() => {
    if (!mountRef.current) return;
    const el = mountRef.current, w = el.clientWidth, h = el.clientHeight, R = 1.8, ic = TEMPORAL[2036];
    const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true });
    renderer.setSize(w, h); renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2)); renderer.setClearColor(0x030712, 1);
    el.appendChild(renderer.domElement); rendererRef.current = renderer;
    const camera = new THREE.PerspectiveCamera(45, w / h, 0.1, 1000); camera.position.z = 5.2; cameraRef.current = camera;
    const scene = new THREE.Scene(), globeGroup = new THREE.Group(); scene.add(globeGroup); globeGroupRef.current = globeGroup;

    // Globe sphere
    const globeMat = new THREE.MeshBasicMaterial({ color: new THREE.Color(...ic.globeColor), transparent: true, opacity: 0.97 });
    globeGroup.add(new THREE.Mesh(new THREE.SphereGeometry(R, 80, 80), globeMat)); matsRef.current.globe = globeMat;

    // Grid lines
    const gridMat = new THREE.LineBasicMaterial({ color: 0x0d1525, transparent: true, opacity: 0.18 });
    for (let lat = -80; lat <= 80; lat += 20) { const pts = []; for (let a = 0; a <= 360; a += 2) pts.push(ll2v(lat, a - 180, R + 0.001)); globeGroup.add(new THREE.Line(new THREE.BufferGeometry().setFromPoints(pts), gridMat)); }
    for (let lng = -180; lng < 180; lng += 30) { const pts = []; for (let a = -90; a <= 90; a += 2) pts.push(ll2v(a, lng, R + 0.001)); globeGroup.add(new THREE.Line(new THREE.BufferGeometry().setFromPoints(pts), gridMat)); }

    // Orbital ring
    const ringMat = new THREE.MeshBasicMaterial({ color: new THREE.Color(...ic.ringColor), transparent: true, opacity: ic.ringOpacity });
    const ring = new THREE.Mesh(new THREE.TorusGeometry(R + 0.04, 0.002, 8, 128), ringMat); ring.rotation.x = Math.PI * 0.5; ring.rotation.z = 0.12;
    globeGroup.add(ring); matsRef.current.ring = ringMat;

    // Atmospheric glow
    const glowMat = new THREE.MeshBasicMaterial({ color: new THREE.Color(...ic.glowColor), transparent: true, opacity: ic.glowIntensity, side: THREE.BackSide });
    globeGroup.add(new THREE.Mesh(new THREE.SphereGeometry(R + 0.1, 64, 64), glowMat)); matsRef.current.glow = glowMat;

    // Connection arcs
    const arcMat = new THREE.LineBasicMaterial({ color: new THREE.Color(...ic.arcColor), transparent: true, opacity: 0.2 });
    CONNECTIONS.forEach(([fk, tk]) => {
      const f = COUNTRIES[fk], t = COUNTRIES[tk], sv = ll2v(f.lat, f.lng, R + 0.006), ev = ll2v(t.lat, t.lng, R + 0.006);
      const mid = new THREE.Vector3().addVectors(sv, ev).multiplyScalar(0.5); mid.normalize().multiplyScalar(R + sv.distanceTo(ev) * 0.28);
      globeGroup.add(new THREE.Line(new THREE.BufferGeometry().setFromPoints(new THREE.QuadraticBezierCurve3(sv, mid, ev).getPoints(48)), arcMat));
    }); matsRef.current.arcs = arcMat;

    // Country markers
    Object.entries(COUNTRIES).forEach(([key, c]) => {
      const g = new THREE.Group(), pos = ll2v(c.lat, c.lng, R + 0.01);
      g.position.copy(pos); g.lookAt(new THREE.Vector3(0, 0, 0)); g.rotateY(Math.PI);
      const iMat = new THREE.MeshBasicMaterial({ color: new THREE.Color(...ic.markerColor) });
      g.add(new THREE.Mesh(new THREE.SphereGeometry(0.02, 10, 10), iMat));
      const rMat = new THREE.MeshBasicMaterial({ color: new THREE.Color(...ic.markerColor), transparent: true, opacity: 0.45, side: THREE.DoubleSide });
      g.add(new THREE.Mesh(new THREE.RingGeometry(0.026, 0.038, 20), rMat));
      g.userData = { key, country: c, iMat, rMat }; globeGroup.add(g); markersRef.current.push(g);
    });

    // Satellites
    const satGeo = new THREE.SphereGeometry(0.005, 4, 4);
    for (let i = 0; i < 300; i++) {
      const sMat = new THREE.MeshBasicMaterial({ color: new THREE.Color(...ic.dotBright), transparent: true, opacity: i < ic.satCount ? 0.55 : 0 });
      const sat = new THREE.Mesh(satGeo, sMat);
      sat.userData = { r: R + 0.22 + Math.random() * 0.5, inc: (Math.random() - 0.5) * Math.PI * 0.85, ph: Math.random() * Math.PI * 2, sp: 0.1 + Math.random() * 0.4 };
      globeGroup.add(sat); satsRef.current.push({ mesh: sat, mat: sMat });
    }

    // Load geography — try local first (offline), fall back to CDN
    const topoLocal = './land-50m.json';
    const topoCDN = 'https://cdn.jsdelivr.net/npm/world-atlas@2/land-50m.json';
    fetch(topoLocal).then(r => { if (!r.ok) throw new Error(); return r.json(); }).catch(() => fetch(topoCDN).then(r => r.json())).then(topo => {
      setLoadingStatus('Processing...'); setTimeout(() => {
        const polys = extractPolygons(topo); setTimeout(() => {
          const pts = genDots(polys, 1.0, 1.6); const dp = new Float32Array(pts.length * 3);
          pts.forEach(([lat, lng], i) => { const v = ll2v(lat, lng, R + 0.003); dp[i * 3] = v.x; dp[i * 3 + 1] = v.y; dp[i * 3 + 2] = v.z; });
          const dg = new THREE.BufferGeometry(); dg.setAttribute('position', new THREE.BufferAttribute(dp, 3));
          const dm = new THREE.PointsMaterial({ color: new THREE.Color(...ic.dotColor), size: 0.014, sizeAttenuation: true, transparent: true, opacity: 0.75 });
          globeGroup.add(new THREE.Points(dg, dm)); matsRef.current.dots = dm; setLoaded(true); setLoadingStatus('');
        }, 50);
      }, 50);
    }).catch(() => { setLoadingStatus('Geography load failed'); setLoaded(true); });

    // Animation loop
    let t = 0;
    const animate = () => {
      t += 0.016; frameRef.current = requestAnimationFrame(animate);
      if (rotRef.current.auto && !mouseRef.current.down) rotRef.current.ty += 0.0007;
      rotRef.current.x += (rotRef.current.tx - rotRef.current.x) * 0.06;
      rotRef.current.y += (rotRef.current.ty - rotRef.current.y) * 0.06;
      globeGroup.rotation.x = rotRef.current.x; globeGroup.rotation.y = rotRef.current.y;
      markersRef.current.forEach(m => { const p = Math.sin(t * 2 + m.position.x * 3); m.children[1].scale.setScalar(1 + p * 0.35); m.userData.rMat.opacity = 0.4 - p * 0.2; });
      satsRef.current.forEach(({ mesh }) => { const { r, inc, ph, sp } = mesh.userData; const a = t * sp + ph; mesh.position.set(Math.cos(a) * r * Math.cos(inc), Math.sin(inc) * r * Math.sin(a * 0.7 + ph), Math.sin(a) * r * Math.cos(inc)); });
      renderer.render(scene, camera);
    };
    animate();

    const onResize = () => { const w2 = el.clientWidth, h2 = el.clientHeight; camera.aspect = w2 / h2; camera.updateProjectionMatrix(); renderer.setSize(w2, h2); };
    window.addEventListener('resize', onResize);
    return () => { window.removeEventListener('resize', onResize); cancelAnimationFrame(frameRef.current); renderer.dispose(); if (el.contains(renderer.domElement)) el.removeChild(renderer.domElement); };
  }, []);

  // Era colour transitions
  useEffect(() => {
    const c = TEMPORAL[era], m = matsRef.current; if (!m.globe) return;
    const dur = 1400, start = Date.now();
    const from = { gc: m.globe.color.clone(), ac: m.arcs.color.clone(), rc: m.ring.color.clone(), ro: m.ring.opacity, wc: m.glow.color.clone(), wo: m.glow.opacity };
    const hd = !!m.dots, fd = hd ? m.dots.color.clone() : null;
    const tick = () => {
      const t = Math.min((Date.now() - start) / dur, 1), e = t < 0.5 ? 2 * t * t : -1 + (4 - 2 * t) * t;
      m.globe.color.lerpColors(from.gc, new THREE.Color(...c.globeColor), e);
      if (hd) m.dots.color.lerpColors(fd, new THREE.Color(...c.dotColor), e);
      m.arcs.color.lerpColors(from.ac, new THREE.Color(...c.arcColor), e);
      m.ring.color.lerpColors(from.rc, new THREE.Color(...c.ringColor), e);
      m.ring.opacity = from.ro + (c.ringOpacity - from.ro) * e;
      m.glow.color.lerpColors(from.wc, new THREE.Color(...c.glowColor), e);
      m.glow.opacity = from.wo + (c.glowIntensity - from.wo) * e;
      satsRef.current.forEach(({ mat }, i) => { mat.opacity = i < c.satCount ? 0.55 : (mat.opacity > 0.01 ? mat.opacity * (1 - e * 0.3) : 0); mat.color.setRGB(...c.dotBright); });
      markersRef.current.forEach(mk => { mk.userData.iMat.color.setRGB(...c.markerColor); mk.userData.rMat.color.setRGB(...c.markerColor); });
      if (t < 1) requestAnimationFrame(tick);
    };
    tick();
  }, [era]);

  // Interaction handlers
  const pDown = useCallback(e => { const cx = e.touches ? e.touches[0].clientX : e.clientX, cy = e.touches ? e.touches[0].clientY : e.clientY; mouseRef.current = { down: true, x: cx, y: cy, sx: cx, sy: cy }; rotRef.current.auto = false; }, []);
  const pMove = useCallback(e => { if (!mouseRef.current.down) return; const cx = e.touches ? e.touches[0].clientX : e.clientX, cy = e.touches ? e.touches[0].clientY : e.clientY; rotRef.current.ty += (cx - mouseRef.current.x) * 0.004; rotRef.current.tx += (cy - mouseRef.current.y) * 0.004; rotRef.current.tx = Math.max(-1.2, Math.min(1.2, rotRef.current.tx)); mouseRef.current.x = cx; mouseRef.current.y = cy; }, []);
  const pUp = useCallback(() => { mouseRef.current.down = false; setTimeout(() => { rotRef.current.auto = true; }, 3000); }, []);
  const handleClick = useCallback(e => {
    if (!rendererRef.current || !cameraRef.current || jActive) return;
    if (Math.abs(e.clientX - mouseRef.current.sx) > 5 || Math.abs(e.clientY - mouseRef.current.sy) > 5) return;
    const rect = rendererRef.current.domElement.getBoundingClientRect();
    const mouse = new THREE.Vector2(((e.clientX - rect.left) / rect.width) * 2 - 1, -((e.clientY - rect.top) / rect.height) * 2 + 1);
    let closest = null, closestDist = Infinity;
    markersRef.current.forEach(mk => {
      const wp = new THREE.Vector3(); mk.getWorldPosition(wp);
      if (cameraRef.current.position.clone().normalize().dot(wp.clone().normalize()) < 0.1) return;
      const sp = wp.clone().project(cameraRef.current);
      const d = mouse.distanceTo(new THREE.Vector2(sp.x, sp.y));
      if (d < 0.1 && d < closestDist) { closest = mk.userData.key; closestDist = d; }
    });
    setSelCountry(closest === selCountry ? null : closest || null);
  }, [selCountry, jActive]);

  // ─── Shared styles ───
  const P = { position: 'absolute', top: '50%', left: '50%', transform: 'translate(-50%,-50%)', background: 'rgba(10,15,25,0.10)', backdropFilter: 'blur(20px)', WebkitBackdropFilter: 'blur(20px)', border: `1px solid ${accentDim}44`, borderRadius: '6px', padding: '28px', maxHeight: '80vh', overflowY: 'auto', animation: 'panelIn 0.3s ease', fontFamily: "'JetBrains Mono','Fira Code','SF Mono',monospace" };
  const btn = (p) => ({ marginTop: p ? '18px' : '6px', width: '100%', padding: p ? '10px' : '7px', fontSize: p ? '9px' : '8px', letterSpacing: p ? '3px' : '2px', fontWeight: p ? 500 : 400, color: p ? '#030712' : '#4b5563', background: p ? accent : 'transparent', border: p ? 'none' : '1px solid rgba(255,255,255,0.06)', borderRadius: '3px', cursor: 'pointer', fontFamily: 'inherit', transition: 'all 0.3s' });
  const tierColor = { hopeful: '#2dd4bf', mixed: '#60a5fa', troubled: '#f87171' };

  // ─── Journey Panel Renderer ───
  const renderJ = () => {
    if (!selCountry) return null;
    const countryName = COUNTRIES[selCountry].name;

    if (jPhase === 'briefing') {
      return (
        <div style={{ ...P, minWidth: '300px', maxWidth: '520px', width: '90vw' }}>
          <div style={{ fontSize: '7px', letterSpacing: '4px', color: '#3e4a5c', marginBottom: '8px' }}>CONTEXT BRIEFING — {countryName} 2036</div>
          <div style={{ fontSize: '11px', color: '#d1d5db', lineHeight: 1.7, whiteSpace: 'pre-line', marginBottom: '20px' }}>{getBriefing(selCountry, 2036)}</div>
          <div style={{ borderTop: '1px solid rgba(255,255,255,0.06)', paddingTop: '14px', marginBottom: '14px' }}>
            {[['POPULATION', cData.pop2036], ['TRADITIONAL EMPLOYMENT', cData.employment2036], ['DECISIONS AHEAD', '9']].map(([l, v], i) => (
              <div key={i} style={{ display: 'flex', justifyContent: 'space-between', padding: '4px 0' }}>
                <span style={{ fontSize: '7px', letterSpacing: '2px', color: '#4b5563' }}>{l}</span>
                <span style={{ fontSize: '11px', color: accent, fontWeight: 300 }}>{v}</span>
              </div>
            ))}
          </div>
          <button onClick={() => setJPhase('node')} style={btn(true)}>BEGIN JOURNEY →</button>
          <button onClick={exitJ} style={btn(false)}>BACK TO GLOBE</button>
        </div>
      );
    }

    if (jPhase === 'node') {
      const nd = nodes[cNode];
      if (!nd) return null;
      return (
        <div style={{ ...P, minWidth: '300px', maxWidth: '560px', width: '90vw' }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '12px' }}>
            <div style={{ fontSize: '7px', letterSpacing: '4px', color: '#3e4a5c' }}>DECISION {cNode + 1} OF 9</div>
            <div style={{ fontSize: '7px', letterSpacing: '2px', color: accent }}>{countryName}</div>
          </div>
          <div style={{ fontSize: '13px', fontWeight: 500, color: '#d1d5db', letterSpacing: '1px', marginBottom: '4px' }}>{nd.title}</div>
          <div style={{ fontSize: '8px', letterSpacing: '1.5px', color: '#6b7280', marginBottom: '16px' }}>{nd.sub.toUpperCase()}</div>
          <div style={{ fontSize: '10px', color: '#9ca3af', lineHeight: 1.7, marginBottom: '20px', paddingBottom: '16px', borderBottom: '1px solid rgba(255,255,255,0.06)' }}>{nd.situation}</div>
          <div style={{ display: 'flex', flexDirection: 'column', gap: '8px' }}>
            {'ABCD'.split('').map(letter => {
              const o = getOption(nd, letter);
              return (
                <button key={letter} onClick={() => makeChoice(letter)} style={{ textAlign: 'left', padding: '12px 14px', background: 'rgba(255,255,255,0.02)', border: '1px solid rgba(255,255,255,0.06)', borderRadius: '4px', cursor: 'pointer', fontFamily: 'inherit', transition: 'all 0.3s' }}
                  onMouseEnter={e => { e.currentTarget.style.borderColor = accent + '66'; e.currentTarget.style.background = 'rgba(255,255,255,0.04)'; }}
                  onMouseLeave={e => { e.currentTarget.style.borderColor = 'rgba(255,255,255,0.06)'; e.currentTarget.style.background = 'rgba(255,255,255,0.02)'; }}>
                  <div style={{ fontSize: '9px', fontWeight: 500, color: accent, letterSpacing: '2px', marginBottom: '4px' }}>[{letter}] {o.label}</div>
                  <div style={{ fontSize: '9px', color: '#9ca3af', lineHeight: 1.6 }}>{o.description}</div>
                </button>
              );
            })}
          </div>
        </div>
      );
    }

    if (jPhase === 'interstitial') {
      const nd = nodes[cNode];
      const chosen = getOption(nd, lastCh);
      return (
        <div style={{ ...P, minWidth: '300px', maxWidth: '480px', width: '90vw' }}>
          <div style={{ fontSize: '7px', letterSpacing: '4px', color: '#3e4a5c', marginBottom: '8px' }}>YOUR CHOICE</div>
          <div style={{ fontSize: '11px', fontWeight: 500, color: accent, letterSpacing: '1px', marginBottom: '16px' }}>[{lastCh}] {chosen.label}</div>
          <div style={{ fontSize: '10px', color: '#d1d5db', lineHeight: 1.8, marginBottom: '20px', paddingBottom: '16px', borderBottom: '1px solid rgba(255,255,255,0.06)' }}>{chosen.consequence}</div>
          <div style={{ fontSize: '7px', letterSpacing: '3px', color: '#3e4a5c', marginBottom: '4px' }}>
            {cNode < 8 ? `NEXT: DECISION ${cNode + 2} OF 9` : 'CALCULATING OUTCOME...'}
          </div>
          <button onClick={advance} style={btn(true)}>{cNode < 8 ? 'CONTINUE →' : 'SEE YOUR OUTCOME →'}</button>
        </div>
      );
    }

    if (jPhase === 'outcome' && outcome) {
      return (
        <div style={{ ...P, minWidth: '300px', maxWidth: '520px', width: '90vw' }}>
          <div style={{ fontSize: '7px', letterSpacing: '4px', color: '#3e4a5c', marginBottom: '8px' }}>{countryName} — YOUR OUTCOME</div>
          <div style={{ fontSize: '16px', fontWeight: 500, color: tierColor[outcome.winner.tier] || accent, letterSpacing: '1.5px', marginBottom: '6px' }}>{outcome.winner.name}</div>
          <div style={{ display: 'inline-block', fontSize: '7px', letterSpacing: '2px', color: '#030712', background: tierColor[outcome.winner.tier] || accent, padding: '2px 8px', borderRadius: '2px', marginBottom: '16px' }}>{outcome.winner.tier.toUpperCase()} OUTCOME</div>
          <div style={{ fontSize: '10px', color: '#d1d5db', lineHeight: 1.8, marginBottom: '20px' }}>{outcome.winner.desc}</div>
          <div style={{ borderTop: '1px solid rgba(255,255,255,0.06)', paddingTop: '14px', marginBottom: '14px' }}>
            <div style={{ fontSize: '7px', letterSpacing: '3px', color: '#3e4a5c', marginBottom: '8px' }}>YOUR DECISIONS</div>
            {decs.map((d, i) => (
              <div key={i} style={{ display: 'flex', gap: '8px', padding: '3px 0', fontSize: '8px' }}>
                <span style={{ color: accent, minWidth: '14px' }}>{d}</span>
                <span style={{ color: '#6b7280' }}>{nodes[i]?.title}</span>
              </div>
            ))}
          </div>
          {outcome.confidence < 30 && (
            <div style={{ fontSize: '8px', color: '#f59e0b', marginBottom: '14px', padding: '8px', background: 'rgba(245,158,11,0.08)', borderRadius: '3px', lineHeight: 1.6 }}>
              CLOSE CALL — Your outcome could easily have been {outcome.runnerUp.name}.
            </div>
          )}
          <div style={{ borderTop: '1px solid rgba(255,255,255,0.06)', paddingTop: '14px', marginBottom: '14px' }}>
            <div style={{ fontSize: '7px', letterSpacing: '3px', color: '#3e4a5c', marginBottom: '8px' }}>NEAR MISSES</div>
            {outcome.ranked.slice(1, 4).map((o, i) => (
              <div key={i} style={{ display: 'flex', justifyContent: 'space-between', padding: '3px 0' }}>
                <span style={{ fontSize: '8px', color: '#6b7280' }}>{o.name}</span>
                <span style={{ fontSize: '8px', color: tierColor[o.tier] || '#6b7280' }}>{o.score}</span>
              </div>
            ))}
          </div>
          <button onClick={startJ} style={btn(true)}>TRY AGAIN →</button>
          <button onClick={exitJ} style={btn(false)}>BACK TO GLOBE</button>
        </div>
      );
    }
    return null;
  };

  // ─── Render ───
  return (
    <div style={{ width: '100%', height: '100vh', background: '#030712', position: 'relative', overflow: 'hidden', fontFamily: "'JetBrains Mono','Fira Code','SF Mono',monospace", userSelect: 'none' }}>
      <div ref={mountRef} style={{ width: '100%', height: '100%', position: 'absolute', cursor: 'grab' }}
        onMouseDown={pDown} onMouseMove={pMove} onMouseUp={pUp} onMouseLeave={pUp}
        onTouchStart={pDown} onTouchMove={pMove} onTouchEnd={pUp} onClick={handleClick} />

      {!loaded && (
        <div style={{ position: 'absolute', top: '50%', left: '50%', transform: 'translate(-50%,-50%)', fontSize: '10px', letterSpacing: '3px', color: '#4b5563', textAlign: 'center' }}>
          <div style={{ width: '24px', height: '24px', border: '2px solid #1a2744', borderTopColor: rgbStr(TEMPORAL[2036].markerColor), borderRadius: '50%', margin: '0 auto 16px', animation: 'spin 1s linear infinite' }} />
          {loadingStatus}
        </div>
      )}

      {/* Globe chrome — hidden during journey */}
      {!jActive && <>
        <div style={{ position: 'absolute', top: 0, left: 0, padding: '28px 32px', opacity: loaded ? 1 : 0, transform: loaded ? 'none' : 'translateY(-10px)', transition: 'all 0.8s ease 0.2s', pointerEvents: 'none' }}>
          <div style={{ fontSize: '9px', letterSpacing: '4px', color: '#3e4a5c', marginBottom: '8px' }}>THE AI TRANSITION EXPLORER</div>
          <h1 style={{ fontSize: 'clamp(22px,3.2vw,34px)', fontWeight: 300, color: '#d1d5db', margin: 0, lineHeight: 1.2, letterSpacing: '-0.5px' }}>
            Every place has a<br /><span style={{ color: accent, fontWeight: 500, transition: 'color 1s' }}>future</span> to choose.
          </h1>
          <p style={{ fontSize: '10px', color: '#4b5563', marginTop: '12px', maxWidth: '260px', lineHeight: 1.6 }}>5 countries · 18 possible futures · 3 time horizons.<br />One interactive thought experiment.</p>
        </div>

        <div style={{ position: 'absolute', top: '210px', left: '32px', opacity: loaded ? 1 : 0, transition: 'all 0.8s ease 0.5s' }}>
          <div style={{ fontSize: '8px', letterSpacing: '4px', color: '#3e4a5c', marginBottom: '14px' }}>TEMPORAL STATES</div>
          <div style={{ display: 'flex', flexDirection: 'column', gap: '4px' }}>
            {Object.entries(TEMPORAL).map(([yr, tc]) => {
              const active = era === parseInt(yr);
              return (
                <button key={yr} onClick={() => setEra(parseInt(yr))} style={{ display: 'flex', alignItems: 'center', gap: '12px', padding: '8px 14px', fontSize: '12px', letterSpacing: '2px', fontWeight: active ? 500 : 300, color: active ? '#e2e8f0' : '#4b5563', background: active ? 'rgba(255,255,255,0.04)' : 'transparent', border: active ? `1px solid ${rgbStr(tc.markerColor)}33` : '1px solid transparent', borderRadius: '4px', cursor: 'pointer', fontFamily: 'inherit', transition: 'all 0.4s', textAlign: 'left', position: 'relative' }}>
                  {active && <div style={{ position: 'absolute', left: 0, top: '25%', height: '50%', width: '2px', background: rgbStr(tc.markerColor), borderRadius: '1px' }} />}
                  <span style={{ fontWeight: active ? 500 : 300, minWidth: '40px' }}>{yr}</span>
                  <span style={{ fontSize: '7px', letterSpacing: '1.5px', color: active ? '#9ca3af' : '#374151', transition: 'color 0.4s' }}>{tc.subtitle}</span>
                </button>
              );
            })}
          </div>
        </div>

        <div style={{ position: 'absolute', bottom: '36px', left: '32px', opacity: loaded ? 1 : 0, transition: 'all 0.8s ease 0.7s', pointerEvents: 'none' }}>
          {[['5', 'COUNTRIES'], ['135', 'DECISION NODES'], ['18', 'POSSIBLE FUTURES']].map(([v, l], i) => (
            <div key={i} style={{ marginBottom: '14px' }}>
              <div style={{ fontSize: 'clamp(24px,3.5vw,38px)', fontWeight: 200, color: accent, lineHeight: 1, letterSpacing: '-1px', transition: 'color 1s' }}>{v}</div>
              <div style={{ fontSize: '7px', letterSpacing: '3px', color: '#3e4a5c', marginTop: '2px' }}>{l}</div>
            </div>
          ))}
        </div>

        <div style={{ position: 'absolute', top: '28px', right: '32px', textAlign: 'right', opacity: loaded ? 1 : 0, transition: 'all 0.8s ease 0.4s', pointerEvents: 'none' }}>
          <div style={{ fontSize: '8px', letterSpacing: '4px', color: '#3e4a5c', marginBottom: '4px' }}>TIME HORIZON</div>
          <div style={{ fontSize: 'clamp(30px,4.5vw,52px)', fontWeight: 200, color: accent, lineHeight: 1, letterSpacing: '-2px', transition: 'color 1s' }}>{cfg.label}</div>
          <div style={{ fontSize: '9px', letterSpacing: '3px', color: '#6b7280', marginTop: '6px' }}>{cfg.subtitle}</div>
          <div style={{ fontSize: '10px', color: '#4b5563', marginTop: '10px', maxWidth: '200px', lineHeight: 1.5, marginLeft: 'auto' }}>{cfg.description}</div>
          <div style={{ marginTop: '14px' }}>
            <div style={{ fontSize: '18px', fontWeight: 200, color: accent, transition: 'color 1s' }}>{cfg.employment}</div>
            <div style={{ fontSize: '7px', letterSpacing: '2px', color: '#3e4a5c' }}>TRADITIONAL EMPLOYMENT</div>
          </div>
        </div>
      </>}

      {/* Country info panel — centred, 90% transparent */}
      {selCountry && cData && !jActive && (
        <div style={{ ...P, minWidth: '220px', maxWidth: '280px' }}>
          <div style={{ fontSize: '7px', letterSpacing: '4px', color: '#3e4a5c', marginBottom: '6px' }}>SELECT COUNTRY</div>
          <div style={{ fontSize: '20px', fontWeight: 300, color: '#d1d5db', letterSpacing: '2px', marginBottom: '2px' }}>{cData.name}</div>
          <div style={{ fontSize: '13px', color: accent, marginBottom: '12px', fontWeight: 300 }}>{cData.label}</div>
          {THEMES[selCountry] && (
            <div style={{ fontSize: '8px', letterSpacing: '1.5px', color: '#9ca3af', lineHeight: 1.6, marginBottom: '16px', paddingBottom: '14px', borderBottom: '1px solid rgba(255,255,255,0.06)' }}>
              {THEMES[selCountry][String(era)]}
            </div>
          )}
          <div>
            {[['PROJECTED POP.', cData.pop2036], ['TRADITIONAL EMPLOYMENT', cData.employment2036], ['TIME HORIZON', cfg.label], ['DECISION NODES', '27'], ['OUTCOMES', '11']].map(([l, v], i) => (
              <div key={i} style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'baseline', padding: '5px 0', borderBottom: '1px solid rgba(255,255,255,0.03)' }}>
                <span style={{ fontSize: '7px', letterSpacing: '2px', color: '#4b5563' }}>{l}</span>
                <span style={{ fontSize: '11px', color: '#d1d5db', fontWeight: 300 }}>{v}</span>
              </div>
            ))}
          </div>
          <button onClick={startJ} style={btn(true)}>BEGIN JOURNEY →</button>
          <button onClick={() => setSelCountry(null)} style={btn(false)}>CLOSE</button>
        </div>
      )}

      {/* Journey panel */}
      {jActive && renderJ()}

      {/* Progress bar */}
      {jActive && jPhase !== 'briefing' && jPhase !== 'outcome' && (
        <div style={{ position: 'absolute', top: '16px', left: '50%', transform: 'translateX(-50%)', display: 'flex', gap: '4px', pointerEvents: 'none' }}>
          {Array.from({ length: 9 }).map((_, i) => (
            <div key={i} style={{ width: '24px', height: '3px', borderRadius: '1.5px', background: i < decs.length ? accent : i === cNode ? accent + '88' : 'rgba(255,255,255,0.08)', transition: 'background 0.4s' }} />
          ))}
        </div>
      )}

      {/* Globe hint */}
      {!selCountry && !jActive && loaded && (
        <div style={{ position: 'absolute', bottom: '22px', left: '50%', transform: 'translateX(-50%)', fontSize: '8px', letterSpacing: '3px', color: '#2a3142', pointerEvents: 'none' }}>
          DRAG TO EXPLORE · CLICK A MARKER TO SELECT
        </div>
      )}

      <style>{`
        @keyframes panelIn { from { opacity:0; transform:translate(-50%,-50%) scale(0.97) } to { opacity:1; transform:translate(-50%,-50%) scale(1) } }
        @keyframes spin { to { transform: rotate(360deg) } }
      `}</style>
    </div>
  );
};

export default GlobeExplorer;
