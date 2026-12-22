// Track layouts. x and z are the ground plane, y is up, w is half the road width in metres. bank>0 lowers the right side.
const rad = Math.PI / 180;
// A full loop that also shifts sideways, so the way out clears the way in. dir: heading, side: unit vector to shift along.
function loop(x, y, z, R, dir, side, shift, w) { const o = []; for (let i = 0; i <= 12; i++) { const a = i / 12 * 360 * rad, u = i / 12; o.push({ p: [x + dir[0] * R * Math.sin(a) + side[0] * shift * u, y + R * (1 - Math.cos(a)), z + dir[1] * R * Math.sin(a) + side[1] * shift * u], up: [-dir[0] * Math.sin(a), Math.cos(a), -dir[1] * Math.sin(a)], w, tag: 'loop' }); } return o; }

const orrery = {
  id: 'orrery', name: 'Aurora Orrery', blurb: 'Race a clockwork galaxy under the northern lights', laps: 3, theme: 'space',
  ribbons: [{ closed: true, w: 9, pts: [
    { p: [0, 0, 150] }, { p: [55, 0, 150] }, { p: [115, 2, 140], bank: -8 }, { p: [160, 8, 104], bank: -18 }, { p: [176, 15, 50], bank: -14 }, { p: [160, 21, 0], bank: 0 },
    { p: [166, 25, -46], bank: 4 }, { p: [150, 30, -92], bank: -20 }, { p: [104, 34, -122], bank: -16 }, { p: [66, 35, -128], bank: 0 }, { p: [44, 35.6, -128] }, { p: [26, 40.5, -128], gap: true, tag: 'jump' }, { p: [-4, 36.5, -128], kink: true },
    { p: [-52, 36, -128] }, ...loop(-92, 36, -128, 20, [-1, 0], [0, -1], 24, 8), { p: [-122, 36, -152], w: 9 }, { p: [-162, 33, -142], bank: -20 }, { p: [-186, 27, -104], bank: -22 }, { p: [-180, 20, -62], bank: -8 },
    { p: [-150, 15, -30], bank: 14 }, { p: [-138, 11, 6], bank: 14 }, { p: [-160, 8, 40], bank: 10 }, { p: [-186, 5, 72], bank: -10 }, { p: [-180, 2, 116], bank: -22 }, { p: [-142, 0, 146], bank: -16 }, { p: [-90, 0, 151], bank: -3 }, { p: [-45, 0, 150] },
  ] }],
  pads: [{ f: .043, d: 0 }, { f: .358, d: 0, w: 15, power: 1.15, time: 1.3 }, { f: .43, d: 0, w: 6, time: 1.6 }, { f: .80, d: 4 }],
  berries: [{ f: .10 }, { f: .265 }, { f: .505, d: [-5, 0, 5] }, { f: .66 }, { f: .885 }],
  hazards: [{ type: 'roll', f: .235, amp: 5.5, speed: .9, r: 1.7 }, { type: 'roll', f: .69, amp: 5, speed: 1.1, r: 1.7 }, { type: 'roll', f: .715, amp: 5, speed: 1.1, phase: 3.1, r: 1.7 }],
};

// Up the rim, through the grumbling face, around the lava lake, over it, and out down the slope.
const grumble = {
  id: 'grumble', name: 'Mount Grumble', blurb: 'Dash through a sleepy volcano before it burps', laps: 3, theme: 'lava', killY: -9,
  ribbons: [{ closed: true, w: 9, pts: [
    { p: [0, 4, 170] }, { p: [50, 4, 170] }, { p: [98, 5, 160], bank: -10 }, { p: [126, 7, 128], bank: -14 }, { p: [116, 8, 92], bank: -4 }, { p: [92, 8, 66], bank: 8 }, { p: [94, 9, 34], bank: 14 }, { p: [124, 11, 14], bank: 8 }, { p: [152, 13, -14], bank: -10 }, { p: [150, 15, -56], bank: -18 },
    { p: [114, 16, -84], bank: -10, tag: 'cave' }, { p: [72, 16, -92], tag: 'cave' }, { p: [34, 15, -92], tag: 'cave', bank: -4 }, { p: [4, 14, -76], bank: -16, tag: 'cave' }, { p: [-8, 13.5, -46], bank: -8 }, { p: [-8, 14, -18] }, { p: [-8, 19.4, 3], gap: true, tag: 'jump' }, { p: [-8, 12, 31], kink: true, w: 11 }, { p: [-10, 11, 62], w: 10 },
    { p: [-28, 10, 88], bank: 16 }, { p: [-62, 9, 90], bank: 18 }, { p: [-84, 9, 62], bank: 16 }, { p: [-78, 10, 24], bank: 4 }, { p: [-80, 12, -14], bank: -4 }, { p: [-104, 15, -46], bank: -14, tag: 'cave' }, { p: [-142, 17, -46], bank: -18, tag: 'cave' }, { p: [-166, 17, -16], bank: -14, tag: 'cave' },
    { p: [-168, 14, 26], bank: -4, hop: true }, { p: [-160, 10, 66], bank: 6 }, { p: [-164, 7, 108], bank: -10 }, { p: [-146, 5, 148], bank: -18 }, { p: [-104, 4, 170], bank: -8 }, { p: [-50, 4, 170] },
  ] },
  { tag: 'bridge', w: 5.2, ai: .3, wall: true, pts: [{ p: [116, 8.2, 92] }, { p: [96, 8.6, 58] }, { p: [70, 11, 26], bank: 0 }, { p: [62, 14.5, -8], bank: -6 }, { p: [72, 16.4, -48], bank: 6 }, { p: [62, 16.6, -76], bank: 14 }, { p: [34, 15.2, -92] }] }],
  pads: [{ f: .035 }, { f: .432, d: 0, w: 17, len: 6, power: 1.2, time: 1.4 }, { f: .565, d: 4 }, { f: .80, d: -3 }, { rib: 1, f: .55, d: 0, w: 4 }],
  berries: [{ f: .115 }, { f: .315 }, { f: .505, d: [-6, -2, 2, 6] }, { f: .735 }, { f: .905 }, { rib: 1, f: .4, d: [-2, 2] }],
  hazards: [{ type: 'vent', f: .165, d: -4, r: 2.1, period: 5 }, { type: 'vent', f: .205, d: 4, r: 2.1, period: 5, phase: 2.2 }, { type: 'vent', f: .60, d: 3.5, r: 2.1, period: 4.5 }, { type: 'vent', f: .63, d: -3.5, r: 2.1, period: 4.5, phase: 2 }, { type: 'roll', f: .84, amp: 5.5, speed: 1.0, r: 1.8 }, { type: 'roll', f: .86, amp: 5.5, speed: 1.0, phase: 2.4, r: 1.8 }],
  // Competitive mode only: what a team can change during the race. `need` ties a road or an obstacle to its change.
  changes: {
    crust: { name: 'Crust Crossing', hint: 'A shortcut rises out of the lava', road: true }, burp: { name: 'Big Burp', hint: 'Fire bursts out of the road' },
    ash: { name: 'Ash Alley', hint: 'A shortcut around the back cave', road: true }, rocks: { name: 'Rumble Rocks', hint: 'Boulders roll across the road' },
  },
  extra: {
    ribbons: [
      { tag: 'crust', need: 'crust', w: 5, ai: .85, wall: true, pts: [{ p: [-8.6, 11.6, 40] }, { p: [-12.5, 11, 56], bank: 3 }, { p: [-21, 10.5, 66.5], bank: 8 }, { p: [-34, 10, 70], bank: 10 }, { p: [-47, 9.8, 65], bank: 10 }, { p: [-56, 9.6, 52], bank: 3 }, { p: [-65, 9.6, 38] }, { p: [-74, 10, 22], bank: -4 }, { p: [-79.4, 10.9, 4] }] },
      { tag: 'crust', need: 'ash', w: 5, ai: .85, wall: true, pts: [{ p: [-78.8, 10.6, 14] }, { p: [-80, 11.7, 0], bank: -2 }, { p: [-85, 12.6, -13], bank: -8 }, { p: [-95, 13.2, -21.5], bank: -11 }, { p: [-107, 13.2, -21], bank: -11 }, { p: [-117, 12.9, -12], bank: -8 }, { p: [-126, 12.5, 3], bank: -2 }, { p: [-139, 12, 25], bank: 2 }, { p: [-153, 11.2, 46], bank: 4 }, { p: [-161, 9.6, 72] }] }],
    pads: [{ rib: 2, f: .55, d: 0, w: 4 }, { rib: 3, f: .5, d: 0, w: 4 }], berries: [{ rib: 2, f: .35, d: [-2, 2] }, { rib: 3, f: .72, d: [-2, 2] }],
    hazards: [...[[.045, -4, 0], [.07, 3.5, 1.6], [.095, -2, 3.2], [.93, 4, .8], [.955, -3.5, 2.4], [.98, 1.5, 4]].map(([f, d, phase]) => ({ need: 'burp', type: 'vent', f, d, phase, r: 2.1, period: 4.8 })),
      ...[[.105, 0], [.13, 2.1], [.405, 4.2]].map(([f, phase]) => ({ need: 'rocks', type: 'roll', f, amp: 5.8, speed: 1.15, phase, r: 1.8 }))],
  },
};
// Toy streets with square corners, a rooftop shortcut, a tunnel under the park and a big bridge back.
const tumble = {
  id: 'tumble', name: 'Tumbletown', blurb: 'Rooftops, ramps and tight corners in a wonky toy city', laps: 3, theme: 'city', killY: -5,
  ribbons: [{ closed: true, lift: true, w: 9, pts: [
    { p: [-40, 0, 150] }, { p: [20, 0, 150] }, { p: [84, 0, 150] }, { p: [116, 0, 147], bank: -3 }, { p: [135, 0, 130], bank: -4 }, { p: [138, 0, 102] }, { p: [138, 0, 76], tag: '' }, { p: [134, 0, 50], bank: -4 }, { p: [114, 0, 36], bank: -4 }, { p: [86, 0, 34] },
    { p: [64, 0, 38] }, { p: [50, 0, 52] }, { p: [30, 0, 59], bank: 5 }, { p: [10, 0, 52] }, { p: [-5, 0, 38] }, { p: [-28, 0, 33] }, { p: [-47, 0, 28], bank: 4 }, { p: [-59, 0, 12], bank: 2 }, { p: [-60, 1, -1] },
    { p: [-60, 4.8, -15], gap: true, tag: 'jump' }, { p: [-60, 0, -41], kink: true, w: 10.5 }, { p: [-60, 0, -62] }, { p: [-53, .4, -84], bank: 5 }, { p: [-30, 2, -96], bank: 4 }, { p: [4, 6.5, -96], tag: 'fly' }, { p: [44, 10, -92], tag: 'fly' }, { p: [84, 11, -86], tag: 'fly', bank: -4 },
    { p: [118, 10.5, -96], bank: -12, tag: 'fly' }, { p: [134, 9.6, -126], bank: -16, tag: 'fly' }, { p: [120, 7.6, -156], bank: -14, tag: 'fly' }, { p: [88, 4.6, -166], bank: -5, tag: 'fly' }, { p: [54, 1.4, -166], tag: 'fly' }, { p: [26, 0, -164] }, { p: [6, 0, -160], tag: 'tunnel', bank: 3 }, { p: [-18, 0, -152], tag: 'tunnel' }, { p: [-46, 0, -152], tag: 'tunnel', bank: -3 }, { p: [-74, 0, -158] },
    { p: [-102, 0, -154], bank: -5 }, { p: [-120, 0, -134], bank: -5 }, { p: [-124, .4, -106] }, { p: [-124, 4.4, -72], tag: 'bridge' }, { p: [-124, 7, -26], tag: 'bridge' }, { p: [-124, 4.4, 18], tag: 'bridge' }, { p: [-124, .3, 48] },
    { p: [-117, 0, 70], bank: -5 }, { p: [-99, 0, 86], bank: 0 }, { p: [-86, 0, 102], bank: 5 }, { p: [-82, 0, 124], bank: -1 }, { p: [-68, 0, 144], bank: -5 },
  ] },
  { tag: 'roof', lift: true, w: 4.6, ai: .35, wall: true, pts: [{ p: [138, 0, 112] }, { p: [130, 1.4, 94] }, { p: [116, 6.6, 76], bank: -2 }, { p: [101, 8.4, 62] }, { p: [88, 9.2, 53], gap: true }, { p: [68, 0, 41], w: 6 }, { p: [52, 0, 48], w: 6 }] },
  { tag: 'plaza', lift: true, w: 5.4, ai: .45, pts: [{ p: [84, 0, 34] }, { p: [62, 0, 28], bank: -3 }, { p: [46, 0, 14], bank: -3 }, { p: [28, 0, 8], bank: 3 }, { p: [10, 0, 14], bank: 4 }, { p: [-6, 0, 26], bank: -2 }, { p: [-28, 0, 33] }] }],
  pads: [{ f: .06, d: 4 }, { f: .338, d: 0, w: 17, len: 6, power: 1.3, time: 1.4 }, { rib: 1, f: .52, d: 0, w: 7, time: 1.2 }, { f: .52, d: 0, w: 5 }, { f: .80, d: -3 }],
  berries: [{ f: .10 }, { f: .245 }, { f: .44 }, { f: .625 }, { f: .77 }, { f: .905 }, { rib: 1, f: .42, d: [-2, 2] }, { rib: 2, f: .5, d: [-3, 0, 3] }],
  hazards: [{ type: 'cross', f: .043, amp: 62, period: 12, phase: 6, len: 7, r: 1.9 }, { type: 'roll', f: .675, amp: 5.6, speed: .8, r: 1.9 }, { type: 'roll', f: .845, amp: 5.6, speed: .9, phase: 1.5, r: 1.9 }],
};
// Inner Ferencváros in Budapest, toy-sized: Kiskörút, the market hall, the Danube bank, Bakáts tér and Ráday utca. North is -z, the river lies to the west.
const ferenc = {
  id: 'ferenc', name: 'Ferencváros Loop', blurb: 'Market stalls, a glass whale and café streets in toy-town Budapest', laps: 3, theme: 'budapest', killY: -7,
  ribbons: [{ closed: true, lift: true, w: 9, pts: [
    { p: [60, 0, -206] }, { p: [10, 0, -206] }, { p: [-26, 0, -205], bank: -2 }, { p: [-50, 0, -198], bank: -4 }, { p: [-60, 0, -182], bank: -2 }, { p: [-60, 0, -160] }, { p: [-60, 0, -138], w: 8.6 }, { p: [-60, 0, -118], w: 7.6, tag: 'hall' }, { p: [-60, 0, -44], w: 7.6, tag: 'hall' }, { p: [-60, 0, -36], w: 8 },
    { p: [-63, 0, -18] }, { p: [-78, .1, -4] }, { p: [-98, .15, 1] }, { p: [-118, 0, 7], bank: -3 }, { p: [-130, 0, 22], bank: -3 }, { p: [-133, 0, 42] }, { p: [-133, 0, 54], w: 8, tag: 'whale' }, { p: [-133, 0, 84], w: 8, tag: 'whale' }, { p: [-133, .12, 106], w: 8, tag: 'whale' }, { p: [-133, .7, 122], w: 8.3 }, { p: [-133, 2.1, 135], w: 8.6 },
    { p: [-133, 4.4, 147], gap: true, drop: true, tag: 'jump' }, { p: [-133, 0, 149], kink: true, w: 10.5 }, { p: [-133, 0, 172], w: 10.5 }, { p: [-132, 0, 190], bank: -2 }, { p: [-122, 0, 210], bank: -4 }, { p: [-100, 0, 219], bank: -2 }, { p: [-60, 0, 220] }, { p: [-22, 0, 220] },
    { p: [8, 0, 214], bank: -4 }, { p: [27, 0, 196], bank: -5 }, { p: [31, 0, 172], bank: -4 }, { p: [31, 0, 152], bank: 2 }, { p: [42, 0, 134], bank: 4 }, { p: [64, 0, 126] }, { p: [90, 0, 122], bank: -3 }, { p: [112, 0, 108], bank: -4 }, { p: [120, 0, 84], w: 8 },
    { p: [120, 0, 60], w: 7.6, tag: 'raday' }, { p: [117, 0, 12], w: 7.6, tag: 'raday' }, { p: [123, 0, -52], w: 7.6, tag: 'raday' }, { p: [120, 0, -110], w: 7.6, tag: 'raday' }, { p: [120, 0, -138], w: 8 }, { p: [120, 0, -168], bank: -2 }, { p: [112, 0, -192], bank: -4 }, { p: [90, 0, -205], bank: -2 },
  ] },
  { tag: 'gallery', w: 4.4, ai: .35, wall: true, pts: [{ p: [-61, 0, -158] }, { p: [-67, .5, -147] }, { p: [-80, 3.4, -134] }, { p: [-88.5, 6.8, -122] }, { p: [-90, 7.75, -112] }, { p: [-90, 7.75, -52] }, { p: [-90, 8.3, -40], gap: true, drop: true, w: 4.4 }, { p: [-90, .3, -38], kink: true, w: 8 }, { p: [-90.5, .3, -26], w: 8 }, { p: [-94.5, .3, -12], w: 7 }, { p: [-104, .2, 0], w: 6 }, { p: [-119, 0, 8], w: 6 }] }],
  pads: [{ f: .035, d: 0 }, { f: .37, d: 0, w: 15, len: 6, power: 1.3, time: 1.4 }, { rib: 1, f: .42, d: 0, w: 6, time: 1.2 }, { f: .72, d: 3 }, { f: .86, d: -3 }],
  berries: [{ f: .06 }, { f: .185, d: [-4.5, -1.5, 1.5, 4.5] }, { f: .315, d: [-4.5, -1.5, 1.5, 4.5] }, { f: .5 }, { f: .625 }, { f: .80, d: [-4.5, -1.5, 1.5, 4.5] }, { rib: 1, f: .5, d: [-2, 2] }],
  hazards: [{ type: 'cross', f: .1147, amp: 64, period: 13, phase: 5, len: 12, r: 1.9 }, { type: 'roll', f: .21, amp: 4.4, speed: .8, r: 1.6 }, { type: 'roll', f: .76, amp: 4.4, speed: .8, r: 1.6 }, { type: 'roll', f: .84, amp: 4.4, speed: .9, phase: 1.6, r: 1.6 },
    { type: 'vent', f: .4335, d: -4.6, r: 2.6, period: 9 }, { type: 'vent', f: .4400, d: 4.6, r: 2.6, period: 9, phase: 4.5 }], // the whale's fountain, left and right in turn
};
export const TRACKS = { orrery, grumble, tumble, ferenc };
