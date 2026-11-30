/* Pigskin Projections redesign: hero football animation + tab scrolling. Applied by .github/redesign/apply.py. */
(function(){
  var go = document.getElementById('goRank');
  if (go) go.addEventListener('click', function(e){ e.preventDefault(); var t=document.getElementById('tab-rank'); if(t) t.click();
    document.getElementById('tabs').scrollIntoView({behavior:'smooth', block:'start'}); });

  document.querySelectorAll('nav.tabs button').forEach(function(b){ b.addEventListener('click', function(){
    var bar = document.getElementById('tabs'); if (bar.getBoundingClientRect().top > 1) bar.scrollIntoView({behavior:'smooth', block:'start'}); }); });
  var cv = document.getElementById('ballviz'); if (!cv || !cv.getContext) return;
  var ctx = cv.getContext('2d'), dots = [], W = 0, H = 0, dpr = 1, mx = -1e4, my = -1e4, run = true, t0 = performance.now();
  var still = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
  function css(v, f){ var s = getComputedStyle(document.documentElement).getPropertyValue(v).trim(); return s || f; }
  function hexA(hex, a){ var m = hex.replace('#',''); if (m.length===3) m = m.split('').map(function(c){return c+c;}).join('');
    var n = parseInt(m,16); return 'rgba('+(n>>16&255)+','+(n>>8&255)+','+(n&255)+','+a+')'; }
  var ACC, INK, G, BALL;

  function build(){
    var r = cv.getBoundingClientRect(); W = r.width; H = r.height; dpr = Math.min(2, window.devicePixelRatio || 1);
    cv.width = W*dpr; cv.height = H*dpr; ctx.setTransform(dpr,0,0,dpr,0,0);
    ACC = css('--accent', '#c84b1c'); INK = css('--ink-3', '#7c8a82');
    dots = [];
    var cx = W*0.52, cy = H*0.5, hw = Math.min(W*0.46, H*0.95), hh = hw*0.5;   // football half-width / half-height
    var R = hw*hw/(2*hh)+hh/2, d = R-hh;                                        // lens from two circles
    G = {cx:cx, cy:cy}; BALL = {hw:hw, hh:hh, ang:-0.32};
    var ang = -0.32, ca = Math.cos(ang), sa = Math.sin(ang);
    var gap = W < 500 ? 9 : 11;
    for (var y = -H; y < H*2; y += gap) for (var x = -W*0.2; x < W*1.2; x += gap){
      var dx = x-cx, dy = y-cy, u = dx*ca + dy*sa, v = -dx*sa + dy*ca;           // ball frame
      var inBall = (u*u + (v-d)*(v-d) < R*R) && (u*u + (v+d)*(v+d) < R*R);
      if (x < -6 || x > W+6 || y < -6 || y > H+6) continue;
      if (inBall){
      }
      var edge = inBall ? 0 : Math.min(1, Math.hypot(u/hw, v/hh) - 1);
      if (!inBall && edge > 0.9) continue;
      dots.push({x:x, y:y, ox:0, oy:0, ball:inBall, ph:(u/hw)*2.2 + (v/hh)*0.8, a: inBall ? 1 : 0.32*(1-edge/0.9)});
    }
  }

  function frame(now){
    if (!run) return;
    var t = (now - t0)/1000;
    ctx.clearRect(0,0,W,H);
    for (var i = 0; i < dots.length; i++){
      var p = dots[i], tx = 0, ty = 0;
      var dx = p.x - mx, dy = p.y - my, dd = dx*dx + dy*dy;
      if (dd < 8100){ var f = (1 - Math.sqrt(dd)/90)*5; var l = Math.sqrt(dd)||1; tx = dx/l*f; ty = dy/l*f; }   // calm push, max 5px
      p.ox += (tx - p.ox)*0.08; p.oy += (ty - p.oy)*0.08;
      var w = still ? 0.5 : 0.5 + 0.5*Math.sin(t*1.1 - p.ph);
      var rad, col;
      if (p.ball){ rad = 1.5 + w*1.5; col = hexA(ACC, 0.55 + w*0.45); }
      else { rad = 1.1; col = hexA(INK, p.a*(0.5 + w*0.5)); }
      ctx.beginPath(); ctx.arc(p.x + p.ox, p.y + p.oy, rad, 0, 6.2832); ctx.fillStyle = col; ctx.fill();
    }
    // laces
    ctx.save(); ctx.translate(G.cx, G.cy); ctx.rotate(BALL.ang);
    ctx.strokeStyle = 'rgba(255,255,255,.95)'; ctx.lineCap = 'round';
    ctx.shadowColor = 'rgba(19,32,26,.18)'; ctx.shadowBlur = 6;
    var lw = Math.max(4, BALL.hh*0.085); ctx.lineWidth = lw;
    ctx.beginPath(); ctx.moveTo(-BALL.hw*0.36, 0); ctx.lineTo(BALL.hw*0.36, 0); ctx.stroke();
    ctx.lineWidth = lw*0.85;
    for (var k = -3; k <= 3; k++){ var lu = k*BALL.hw*0.1; ctx.beginPath(); ctx.moveTo(lu, -BALL.hh*0.17); ctx.lineTo(lu, BALL.hh*0.17); ctx.stroke(); }
    ctx.restore();
    if (!still) requestAnimationFrame(frame);
  }
  build(); requestAnimationFrame(frame);
  var rt; window.addEventListener('resize', function(){ clearTimeout(rt); rt = setTimeout(function(){ build(); if (still) requestAnimationFrame(frame); }, 150); });
  cv.parentNode.addEventListener('pointermove', function(e){ var r = cv.getBoundingClientRect(); mx = e.clientX - r.left; my = e.clientY - r.top; });
  cv.parentNode.addEventListener('pointerleave', function(){ mx = my = -1e4; });
  if ('IntersectionObserver' in window) new IntersectionObserver(function(es){ var vis = es[0].isIntersecting;
    if (vis && !run){ run = true; if (!still) requestAnimationFrame(frame); } else if (!vis) run = false; }).observe(cv);
})();
