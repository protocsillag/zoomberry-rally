// Two ways to reach a race host: inside this page (solo) or the laptop on the same wifi.
import { Room } from '../shared/room.js';
export class SoloLink { constructor(onmsg) { this.solo = true; this.room = new Room((id, m) => onmsg(m), { solo: true }); } join(profile) { const p = this.room.join(profile, null, { boss: true }); this.id = p.id; } send(m) { this.room.onMessage(this.id, m); } update(dt) { this.room.update(dt); } now() { return this.room.now + this.room.acc; } close() { this.closed = true; } }
export class WsLink {
  constructor(onmsg, onstate) { this.onmsg = onmsg; this.onstate = onstate; this.off = null; this.best = 1e9; this.tries = 0; }
  join(profile, opt = {}) { this.profile = profile; this.opt = opt; this.open(); }
  open() { const ws = this.ws = new WebSocket((location.protocol === 'https:' ? 'wss://' : 'ws://') + location.host + '/play'); let tok = null; try { tok = sessionStorage.getItem('zb-token'); } catch { /* private mode */ }
    ws.onopen = () => { this.tries = 0; this.best = 1e9; ws.send(JSON.stringify({ t: 'join', profile: this.profile, token: tok, watch: this.opt.watch })); this.onstate('on'); this.ping(); clearInterval(this.pi); this.pi = setInterval(() => this.ping(), 1500); };
    ws.onmessage = (e) => { const m = JSON.parse(e.data); if (m.t === 'hi') { this.id = m.id; try { sessionStorage.setItem('zb-token', m.token); } catch { /* fine */ } if (this.off === null) this.off = m.now - performance.now() / 1000; } if (m.t === 'pong') { const n = performance.now() / 1000, rtt = n - m.c; this.rtt = rtt; this.best = Math.min(this.best * 1.02, rtt); if (rtt <= this.best * 1.3 + .002) { const o = m.now + rtt / 2 - n; this.off = this.off === null || Math.abs(o - this.off) > .25 ? o : this.off + (o - this.off) * .25; } return; } if (m.t === 'full') { this.closed = true; ws.close(); } this.onmsg(m); };
    ws.onclose = () => { clearInterval(this.pi); if (this.closed) return; this.onstate('off'); setTimeout(() => !this.closed && this.open(), Math.min(4000, 400 * 2 ** this.tries++)); }; }
  ping() { this.send({ t: 'ping', c: performance.now() / 1000 }); } send(m) { if (this.ws?.readyState === 1) this.ws.send(JSON.stringify(m)); } update() { } now() { return performance.now() / 1000 + (this.off ?? 0); } close() { this.closed = true; clearInterval(this.pi); this.ws?.close(); }
}
export async function findHost() { try { const r = await fetch('host.json', { cache: 'no-store' }); if (!r.ok) return null; const j = await r.json(); return j.game === 'zoomberry' ? j : null; } catch { return null; } }
