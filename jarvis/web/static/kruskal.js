/* Kruskal-Szekeres simulation.
 *
 * Plot:    horizontal axis = X = (V - U)/2,   vertical axis = T = (U + V)/2.
 * Region I   (exterior)         X > |T|
 * Region II  (BH interior)      T > |X|
 * Region III (parallel ext.)    -X > |T|
 * Region IV  (white hole)       -T > |X|
 * Horizons:    T = ±X     (the lines U=0 and V=0)
 * Singularity: T² - X² = 1  (UV = 1)
 *
 * Animated mode:
 *   Past-infinity g(V) launches at V = -V0, U = -∞ (off-screen left).
 *   It propagates along constant U at the speed of light:
 *     V increases over time, position is (T,X) = ((U+V)/2, (V-U)/2).
 *   When V > 0, we cross the future horizon and the mode maps via V → 1/U
 *   into the interior — we draw the corresponding h(U) trajectory along
 *   constant V toward the singularity.
 */

const canvas = document.getElementById('kruskal');
const ctx = canvas.getContext('2d');
const clockEl = document.getElementById('clock');

const omegaPrimeEl = document.getElementById('omega-prime');
const omegaPrimeValEl = document.getElementById('omega-prime-val');
const kappaEl = document.getElementById('kappa');
const kappaValEl = document.getElementById('kappa-val');
const omegaEl = document.getElementById('omega');
const omegaValEl = document.getElementById('omega-val');
const speedEl = document.getElementById('speed');
const speedValEl = document.getElementById('speed-val');
const playPauseBtn = document.getElementById('play-pause');
const resetBtn = document.getElementById('reset');

const modePosEl = document.getElementById('mode-pos');
const mappedUEl = document.getElementById('mapped-u');
const betaSqEl = document.getElementById('beta-sq');
const tUuEl = document.getElementById('t-uu');

// ── Coordinate transform: (T, X) world → canvas pixels ───────────────
const VIEW_RANGE = 2.5;  // ±VIEW_RANGE in T and X
function worldToPx(T, X) {
    const w = canvas.width, h = canvas.height;
    const scale = Math.min(w, h) / (2 * VIEW_RANGE);
    return {
        x: w / 2 + X * scale,
        y: h / 2 - T * scale, // canvas y is inverted
    };
}

// ── Clock ─────────────────────────────────────────────────────────────
function pad(n) { return n.toString().padStart(2, '0'); }
function tickClock() {
    const d = new Date();
    clockEl.textContent = `${pad(d.getHours())}:${pad(d.getMinutes())}:${pad(d.getSeconds())}`;
}
tickClock(); setInterval(tickClock, 1000);

// ── Simulation state ──────────────────────────────────────────────────
const state = {
    omegaPrime: parseFloat(omegaPrimeEl.value),
    kappa: parseFloat(kappaEl.value),
    omega: parseFloat(omegaEl.value),
    speed: parseFloat(speedEl.value),
    playing: true,
    t: 0,        // simulation parameter (advances over time)
    U: -2.0,     // current null coord on the V trajectory (held constant before horizon)
};

function bindRange(el, valEl, key, formatter = v => v.toFixed(2)) {
    el.addEventListener('input', () => {
        state[key] = parseFloat(el.value);
        valEl.textContent = formatter(state[key]);
        updateReadouts();
    });
    valEl.textContent = formatter(state[key]);
}
bindRange(omegaPrimeEl, omegaPrimeValEl, 'omegaPrime');
bindRange(kappaEl,      kappaValEl,      'kappa');
bindRange(omegaEl,      omegaValEl,      'omega');
bindRange(speedEl,      speedValEl,      'speed', v => v.toFixed(2) + '×');

playPauseBtn.addEventListener('click', () => {
    state.playing = !state.playing;
    playPauseBtn.textContent = state.playing ? '⏸ Pause' : '▶ Play';
});

resetBtn.addEventListener('click', () => {
    state.t = 0;
});

// ── Physics formulae ──────────────────────────────────────────────────
// |β_ωω'|² = (ω' / ωκ) · 1 / sinh(πω'/κ)
function betaSquared(omegaPrime, omega, kappa) {
    const arg = Math.PI * omegaPrime / kappa;
    if (arg > 700) return 0;       // numerical guard
    const sinh = Math.sinh(arg);
    if (sinh === 0) return Infinity;
    return (omegaPrime / (omega * kappa)) / sinh;
}

// ⟨T_UU⟩ ~ 1/U² — symbolic divergence near singularity
function stressEnergy(U) {
    const u = Math.abs(U);
    if (u < 1e-3) return Infinity;
    return 1 / (u * u);
}

function fmt(v) {
    if (!isFinite(v)) return '∞';
    if (Math.abs(v) < 1e-3 || Math.abs(v) > 1e4) return v.toExponential(2);
    return v.toFixed(3);
}

function updateReadouts() {
    const b2 = betaSquared(state.omegaPrime, state.omega, state.kappa);
    betaSqEl.textContent = fmt(b2);
}
updateReadouts();

// ── Drawing ───────────────────────────────────────────────────────────
function drawBackground() {
    ctx.fillStyle = '#050a14';
    ctx.fillRect(0, 0, canvas.width, canvas.height);

    // Subtle grid in T,X
    ctx.strokeStyle = 'rgba(30, 192, 255, 0.06)';
    ctx.lineWidth = 1;
    for (let v = -VIEW_RANGE; v <= VIEW_RANGE; v += 0.5) {
        const a = worldToPx(v, -VIEW_RANGE);
        const b = worldToPx(v, VIEW_RANGE);
        ctx.beginPath(); ctx.moveTo(a.x, a.y); ctx.lineTo(b.x, b.y); ctx.stroke();
        const c = worldToPx(-VIEW_RANGE, v);
        const d = worldToPx(VIEW_RANGE, v);
        ctx.beginPath(); ctx.moveTo(c.x, c.y); ctx.lineTo(d.x, d.y); ctx.stroke();
    }
}

function drawRegions() {
    const w = canvas.width, h = canvas.height;
    const c = worldToPx(0, 0);
    const r = Math.min(w, h) / 2;

    // Region I (right): exterior — cyan tint
    ctx.fillStyle = 'rgba(30, 192, 255, 0.06)';
    ctx.beginPath();
    ctx.moveTo(c.x, c.y);
    ctx.lineTo(c.x + r, c.y - r);  // up-right corner (T=X=r)
    ctx.lineTo(c.x + r, c.y + r);  // down-right corner (T=-X)
    ctx.closePath(); ctx.fill();

    // Region II (interior, top) — between horizons + below singularity. Red tint.
    ctx.fillStyle = 'rgba(255, 80, 80, 0.07)';
    ctx.beginPath();
    ctx.moveTo(c.x, c.y);
    ctx.lineTo(c.x + r, c.y - r);
    // sample the singularity hyperbola T = sqrt(1 + X²)
    for (let x = VIEW_RANGE; x >= -VIEW_RANGE; x -= 0.05) {
        const T = Math.sqrt(1 + x * x);
        if (T > VIEW_RANGE) continue;
        const p = worldToPx(T, x);
        ctx.lineTo(p.x, p.y);
    }
    ctx.lineTo(c.x - r, c.y - r);
    ctx.closePath(); ctx.fill();

    // Region III (left) — dim
    ctx.fillStyle = 'rgba(120, 130, 150, 0.04)';
    ctx.beginPath();
    ctx.moveTo(c.x, c.y);
    ctx.lineTo(c.x - r, c.y - r);
    ctx.lineTo(c.x - r, c.y + r);
    ctx.closePath(); ctx.fill();

    // Region IV (white hole) — dim
    ctx.fillStyle = 'rgba(120, 130, 150, 0.04)';
    ctx.beginPath();
    ctx.moveTo(c.x, c.y);
    ctx.lineTo(c.x + r, c.y + r);
    ctx.lineTo(c.x - r, c.y + r);
    ctx.closePath(); ctx.fill();
}

function drawHorizons() {
    const c = worldToPx(0, 0);
    const r = Math.min(canvas.width, canvas.height) / 2;
    ctx.strokeStyle = 'rgba(30, 192, 255, 0.7)';
    ctx.lineWidth = 2;
    ctx.shadowBlur = 8; ctx.shadowColor = 'rgba(30, 192, 255, 0.6)';
    // Future horizon: T = X (up-right diagonal through origin)
    ctx.beginPath(); ctx.moveTo(c.x - r, c.y + r); ctx.lineTo(c.x + r, c.y - r); ctx.stroke();
    // Past horizon: T = -X
    ctx.beginPath(); ctx.moveTo(c.x - r, c.y - r); ctx.lineTo(c.x + r, c.y + r); ctx.stroke();
    ctx.shadowBlur = 0;
}

function drawSingularities() {
    ctx.strokeStyle = 'rgba(255, 60, 60, 0.85)';
    ctx.lineWidth = 2.2;
    ctx.shadowBlur = 10; ctx.shadowColor = 'rgba(255, 60, 60, 0.5)';
    ctx.setLineDash([5, 5]);
    // Future singularity: T = +sqrt(1 + X²), in region II
    ctx.beginPath();
    let first = true;
    for (let x = -VIEW_RANGE; x <= VIEW_RANGE; x += 0.02) {
        const T = Math.sqrt(1 + x * x);
        if (T > VIEW_RANGE) continue;
        const p = worldToPx(T, x);
        if (first) { ctx.moveTo(p.x, p.y); first = false; }
        else ctx.lineTo(p.x, p.y);
    }
    ctx.stroke();
    // Past singularity: T = -sqrt(1 + X²)
    ctx.beginPath();
    first = true;
    for (let x = -VIEW_RANGE; x <= VIEW_RANGE; x += 0.02) {
        const T = -Math.sqrt(1 + x * x);
        if (T < -VIEW_RANGE) continue;
        const p = worldToPx(T, x);
        if (first) { ctx.moveTo(p.x, p.y); first = false; }
        else ctx.lineTo(p.x, p.y);
    }
    ctx.stroke();
    ctx.setLineDash([]);
    ctx.shadowBlur = 0;
}

function drawLabels() {
    ctx.fillStyle = 'rgba(30, 192, 255, 0.5)';
    ctx.font = '11px "JetBrains Mono", monospace';
    ctx.textAlign = 'center';

    const place = (T, X, txt, color) => {
        const p = worldToPx(T, X);
        ctx.fillStyle = color;
        ctx.fillText(txt, p.x, p.y);
    };
    place(-0.05, 1.85, 'I  exterior',         'rgba(30, 192, 255, 0.7)');
    place(1.65, 0,    'II  interior',         'rgba(255, 100, 100, 0.7)');
    place(-0.05, -1.85, 'III',                 'rgba(180, 180, 180, 0.45)');
    place(-1.65, 0,    'IV  (white hole)',     'rgba(180, 180, 180, 0.45)');
    place(1.95, 1.95, 'I⁺',                    'rgba(30, 192, 255, 0.6)');
    place(-1.95, 1.95, 'I⁻',                   'rgba(255, 140, 26, 0.85)');
    // Singularity label
    ctx.fillStyle = 'rgba(255, 60, 60, 0.7)';
    ctx.fillText('singularity (UV=1)', worldToPx(2.05, 0).x, worldToPx(2.05, 0).y);
}

// Mode trajectory: from I⁻ along constant U toward future horizon.
// We pick U = U0 (a fixed negative value) and let V sweep from -V0 to +V0.
// X = (V - U)/2,  T = (V + U)/2.
const U0 = -1.5;       // chosen so the V-mode starts well outside
const VStart = -2.5;   // off-screen left start
const VEnd   =  2.5;   // off-screen right end
const SIM_PERIOD = 6;  // seconds per full sweep

function currentV() {
    const phase = (state.t / SIM_PERIOD) % 1;
    return VStart + (VEnd - VStart) * phase;
}

function drawModeTrajectoryV() {
    // Trail: dashed line along the full trajectory (constant U = U0).
    ctx.strokeStyle = 'rgba(255, 140, 26, 0.25)';
    ctx.lineWidth = 1.5;
    ctx.setLineDash([3, 4]);
    const a = worldToPx((VStart + U0) / 2, (VStart - U0) / 2);
    const b = worldToPx((VEnd   + U0) / 2, (VEnd   - U0) / 2);
    ctx.beginPath(); ctx.moveTo(a.x, a.y); ctx.lineTo(b.x, b.y); ctx.stroke();
    ctx.setLineDash([]);
}

function drawModeTrajectoryU() {
    // Interior counterpart: along constant V_interior toward singularity.
    // Show a faint U-axis trajectory at V = some positive value.
    const Vint = 0.6;   // arbitrary interior V slice
    ctx.strokeStyle = 'rgba(0, 255, 136, 0.25)';
    ctx.lineWidth = 1.5;
    ctx.setLineDash([3, 4]);
    const Ustart = 0.05;
    const Uend = 1.5;
    const a = worldToPx((Ustart + Vint) / 2, (Vint - Ustart) / 2);
    const b = worldToPx((Uend   + Vint) / 2, (Vint - Uend  ) / 2);
    ctx.beginPath(); ctx.moveTo(a.x, a.y); ctx.lineTo(b.x, b.y); ctx.stroke();
    ctx.setLineDash([]);
}

function drawModeWavePacket() {
    const V = currentV();
    const T = (V + U0) / 2;
    const X = (V - U0) / 2;
    if (Math.abs(T) > VIEW_RANGE || Math.abs(X) > VIEW_RANGE) return;

    const p = worldToPx(T, X);

    // Wave-packet visualization: oscillating intensity around the point.
    const ω = state.omegaPrime;
    const intensity = 0.5 + 0.5 * Math.cos(ω * V * 2);

    ctx.shadowBlur = 18;
    ctx.shadowColor = 'rgba(255, 140, 26, 0.9)';
    ctx.fillStyle = `rgba(255, 140, 26, ${0.6 + 0.4 * intensity})`;
    ctx.beginPath();
    ctx.arc(p.x, p.y, 7 + 3 * intensity, 0, Math.PI * 2);
    ctx.fill();
    ctx.shadowBlur = 0;

    // Tag
    ctx.fillStyle = 'rgba(255, 200, 140, 0.85)';
    ctx.font = '10px "JetBrains Mono", monospace';
    ctx.textAlign = 'left';
    ctx.fillText(`g(V), V=${V.toFixed(2)}`, p.x + 12, p.y - 10);

    return { V, T, X };
}

function drawMappedInteriorMode(V) {
    // V → 1/U gives the interior mode position along the U trajectory.
    if (V <= 0.01) return;  // mapping only meaningful for V > 0 (post-horizon)
    const U = 1 / V;
    if (U > VIEW_RANGE) return;
    const Vint = 0.6;
    const T = (U + Vint) / 2;
    const X = (Vint - U) / 2;
    const p = worldToPx(T, X);

    ctx.shadowBlur = 18;
    ctx.shadowColor = 'rgba(0, 255, 136, 0.85)';
    ctx.fillStyle = 'rgba(0, 255, 136, 0.85)';
    ctx.beginPath();
    ctx.arc(p.x, p.y, 7, 0, Math.PI * 2);
    ctx.fill();
    ctx.shadowBlur = 0;

    ctx.fillStyle = 'rgba(140, 255, 200, 0.85)';
    ctx.font = '10px "JetBrains Mono", monospace';
    ctx.textAlign = 'left';
    ctx.fillText(`h(U), U=${U.toFixed(2)}`, p.x + 12, p.y - 10);

    // Connection arrow from V mode to U mode (the V → 1/U mapping)
    const Vp = worldToPx((V + U0) / 2, (V - U0) / 2);
    ctx.strokeStyle = 'rgba(255, 140, 26, 0.5)';
    ctx.lineWidth = 1;
    ctx.setLineDash([2, 3]);
    ctx.beginPath(); ctx.moveTo(Vp.x, Vp.y); ctx.lineTo(p.x, p.y); ctx.stroke();
    ctx.setLineDash([]);

    return { U };
}

function drawAxes() {
    const c = worldToPx(0, 0);
    const r = Math.min(canvas.width, canvas.height) / 2;
    ctx.strokeStyle = 'rgba(180, 200, 220, 0.25)';
    ctx.lineWidth = 1;
    ctx.beginPath(); ctx.moveTo(c.x, c.y - r); ctx.lineTo(c.x, c.y + r); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(c.x - r, c.y); ctx.lineTo(c.x + r, c.y); ctx.stroke();
    ctx.fillStyle = 'rgba(180, 200, 220, 0.6)';
    ctx.font = '11px "JetBrains Mono", monospace';
    ctx.textAlign = 'center';
    ctx.fillText('T', c.x + 10, 18);
    ctx.fillText('X', canvas.width - 14, c.y - 6);
}

// ── Main draw loop ────────────────────────────────────────────────────
let last = performance.now();
function frame(now) {
    const dt = (now - last) / 1000;
    last = now;
    if (state.playing) state.t += dt * state.speed;

    drawBackground();
    drawRegions();
    drawAxes();
    drawHorizons();
    drawSingularities();
    drawLabels();
    drawModeTrajectoryV();
    drawModeTrajectoryU();

    const v = drawModeWavePacket();
    let interior = null;
    if (v) interior = drawMappedInteriorMode(v.V);

    // Update text readouts
    if (v) {
        modePosEl.textContent = `V = ${v.V.toFixed(2)}, U₀ = ${U0.toFixed(2)}`;
    }
    if (interior) {
        mappedUEl.textContent = `U = ${interior.U.toFixed(3)}`;
        tUuEl.textContent = fmt(stressEnergy(interior.U));
    } else if (v && v.V <= 0) {
        mappedUEl.textContent = '— (pre-horizon)';
        tUuEl.textContent = '—';
    } else if (v && v.V > 0 && 1 / v.V > VIEW_RANGE) {
        mappedUEl.textContent = '(off-screen)';
        tUuEl.textContent = '—';
    }

    requestAnimationFrame(frame);
}
requestAnimationFrame(frame);
