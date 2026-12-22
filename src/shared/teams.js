// Competitive mode: teams, passing power-ups, the teamwork meter and the points table. All the numbers to tune live here.
export const TEAMS = [
  { id: 'rasp', name: 'Raspberries', color: '#e8316f', dark: '#8f0f3f' }, { id: 'blue', name: 'Blueberries', color: '#3f7bff', dark: '#1c3f9e' },
  { id: 'goose', name: 'Gooseberries', color: '#5fbf36', dark: '#2f6d17' }, { id: 'cloud', name: 'Cloudberries', color: '#ff9d1f', dark: '#a85a00' },
];
// line-up -> [racers in a team, teams]
export const LINEUPS = { '2v2': [2, 2], '3v3': [3, 2], '2v2v2': [2, 3], '4v4': [4, 2], '2v2v2v2': [2, 4] };
export const seats = (l) => LINEUPS[l][0] * LINEUPS[l][1];
export const lineupFor = (want, humans) => LINEUPS[want] && seats(want) >= humans ? want : humans <= 4 ? '2v2' : humans <= 6 ? '3v3' : '4v4';
export const PASS_TIME = .9;                                  // seconds a passed power-up is in the air
export const METER = { pass: .15, hit: .035, megaHit: .07, draft: .025 }; // share of the teamwork meter; draft is per second behind a teammate
export const PICK_TIME = 7, WARNING = 3.2, HEAD_START = 20;   // seconds to choose, seconds of warning, seconds the choosing team has it alone
export const RUSH = { name: 'Team Rush', hint: 'A boost and a shield for your whole team' };
// what a passed power-up does
export const MEGA = { fizz: 'Mega Fizz', jelly: 'Jelly Wall', bee: 'Twin Bees', snow: 'Giant Snowball', bubble: 'Team Bubble', frog: 'Mega Frog', disco: 'Mega Disco', comet: 'Mega Comet' };
// who gets a passed power-up: empty hands first, then the nearest teammate. l: [{ slot, team, done, prog, item, next }]
export const pickMate = (l, me) => l.filter(o => o !== me && o.team === me.team && !o.done && !o.next).sort((a, b) => (a.item ? 1 : 0) - (b.item ? 1 : 0) || Math.abs(a.prog - me.prog) - Math.abs(b.prog - me.prog))[0];
// grid order that is fair to every team: A B B A A B B A
export function mixTeams(teams) { const o = [], n = Math.max(...teams.map(t => t.length)); for (let i = 0; i < n; i++) o.push(...(i % 2 ? [...teams].reverse() : teams).map(t => t[i]).filter(Boolean)); return o; }
// ---- high scores: the best campaign totals, kept apart by team size and number of races, because bigger teams and longer campaigns score more
export const BOARD = 8;
export function cleanScores(l) { return (Array.isArray(l) ? l : []).filter(e => e && Number.isFinite(e.points) && [2, 3, 4].includes(e.size) && Array.isArray(e.names) && Number.isFinite(e.at)).map(e => ({ team: Math.min(3, Math.max(0, e.team | 0)), size: e.size, races: Math.min(20, Math.max(1, e.races | 0 || 3)), points: e.points | 0, names: e.names.slice(0, 4).map(n => String(n).slice(0, 14)), bots: e.bots | 0, level: String(e.level).slice(0, 10), won: !!e.won, at: e.at })); }
export function addScores(list, add) { const all = [...cleanScores(list), ...add].sort((a, b) => b.points - a.points || a.at - b.at); const left = {}; return [2, 3, 4].flatMap(z => all.filter(e => e.size === z && (left[z + '/' + e.races] = (left[z + '/' + e.races] ?? BOARD) - 1) >= 0)); }
