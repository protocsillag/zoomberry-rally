// Team badges and track change pictures, drawn as small SVGs so they stay sharp. Every team has its own berry shape as well as its colour.
import { TEAMS } from '../shared/teams.js';
const leaf = '<path d="M12 6C9 6 7.5 4 7.6 1.8 10 1.6 11.6 2.8 12 4.6 12.4 2.8 14 1.6 16.4 1.8 16.5 4 15 6 12 6Z" fill="#3f8a22"/>', dots = (l, r, c, d) => l.map(([x, y]) => `<circle cx="${x}" cy="${y}" r="${r}" fill="${c}" stroke="${d}" stroke-width="1.2"/>`).join('');
const SHAPE = {
  rasp: (c, d) => dots([[7.6, 9], [12, 8], [16.4, 9], [6.8, 13], [11, 12.6], [15.4, 12.6], [17.6, 13.2], [9, 16.8], [13.4, 16.8], [11.6, 20.4]], 2.9, c, d) + leaf,
  blue: (c, d) => `<circle cx="12" cy="13" r="9.4" fill="${c}" stroke="${d}" stroke-width="1.6"/><path d="M12 5.6l1.7 3 3.4-.5-1.9 2.9 1.9 2.8-3.4-.4-1.7 3-1.7-3-3.4.4 1.9-2.8-1.9-2.9 3.4.5z" fill="${d}"/>`,
  goose: (c, d) => `<ellipse cx="12" cy="13.6" rx="7.8" ry="9" fill="${c}" stroke="${d}" stroke-width="1.6"/><path d="M12 5v17.2M8.4 6.4c-2.4 4.6-2.4 10 0 14.4M15.6 6.4c2.4 4.6 2.4 10 0 14.4" stroke="#fff" stroke-opacity=".75" stroke-width="1.3" fill="none"/><path d="M12 5.4 9.6 1.4h4.8z" fill="${d}"/>`,
  cloud: (c, d) => dots([[7, 12], [17, 12], [12, 9.4], [9, 17.4], [15, 17.4]], 4.6, c, d) + `<circle cx="12" cy="14" r="3.2" fill="${c}"/>` + leaf,
};
export const badge = (t, s = 24) => { const e = TEAMS[t]; return e ? `<svg class="badge" width="${s}" height="${s}" viewBox="0 0 24 24" role="img" aria-label="${e.name}">${SHAPE[e.id](e.color, e.dark)}</svg>` : ''; };
const PIC = {
  crust: '<path d="M4 38c6-5 10 5 16 0s10 5 16 0 6 2 8 1v7H4z" fill="#ff6a1a"/><path d="M6 33C14 33 14 17 24 17S34 8 42 8" stroke="#2a0f33" stroke-width="12" fill="none" stroke-linecap="round"/><path d="M6 33C14 33 14 17 24 17S34 8 42 8" stroke="#ffc52e" stroke-width="2.5" stroke-dasharray="4 4" fill="none"/>',
  ash: '<path d="M4 44 20 12l8 12 6-8 12 28z" fill="#7a6a8c"/><path d="M8 40c10 0 6-14 16-14s6 12 18 10" stroke="#2a0f33" stroke-width="10" fill="none" stroke-linecap="round"/><path d="M8 40c10 0 6-14 16-14s6 12 18 10" stroke="#ffc52e" stroke-width="2.5" stroke-dasharray="4 4" fill="none"/>',
  burp: '<path d="M24 3c3 9 13 12 13 25a13 13 0 0 1-26 0c0-7 4-9 5-15 4 2 5 5 5 8 3-5 4-10 3-18z" fill="#ff5a1f"/><path d="M24 20c2 6 7 7 7 13a7 7 0 0 1-14 0c0-5 5-7 7-13z" fill="#ffc52e"/><path d="M5 44h38" stroke="#2a0f33" stroke-width="5" stroke-linecap="round"/>',
  rocks: '<path d="M6 30l5-11 10-4 8 7 1 11-9 6H11z" fill="#7a6a8c" stroke="#2a0f33" stroke-width="3" stroke-linejoin="round"/><path d="M27 18l4-9 9-2 5 7-2 9-8 3z" fill="#a493b8" stroke="#2a0f33" stroke-width="3" stroke-linejoin="round"/><path d="M4 44h40" stroke="#2a0f33" stroke-width="5" stroke-linecap="round"/>',
  rush: '<path d="M27 3 9 27h12l-4 18 21-26H25z" fill="#ffc52e" stroke="#2a0f33" stroke-width="3" stroke-linejoin="round"/>',
};
export const changePic = (id) => `<svg width="48" height="48" viewBox="0 0 48 48" aria-hidden="true">${PIC[id] ?? PIC.rush}</svg>`;
