# Zoomberry Rally

A colourful party kart racer that runs in the browser. Race alone against computer drivers, or host a game on a laptop and let up to eight people join from phones and laptops on the same wifi.

- 4 tracks: a galaxy ride under the northern lights, a sleepy volcano, a toy city with ramps, a tunnel and a rooftop shortcut, and a toy-sized Ferencváros in Budapest with a market hall, a glass whale and café streets
- 9 drivers, 8 karts, 10 hats and 8 power-ups
- Single races or a cup over all four tracks, with easy, medium and hard rivals
- Competitive mode for teams of 2, 3 or 4, as a single race or a campaign over all tracks with a high score board

## Play

1. Press **Code > Download ZIP** on GitHub and unzip it.
2. Open the `play` folder.
3. On a Mac, double-click **Start Zoomberry.command**. On Windows, double-click **Start Zoomberry (Windows).bat**.
4. The game opens in your browser and shows a QR code. Friends on the same wifi scan it to join.

The host runs on [Node.js](https://nodejs.org) 18 or newer. The Mac starter offers to download it if it is missing. `play/Read me.txt` covers Mac security messages, connection problems and controls.

| | Laptop | Phone |
|---|---|---|
| Steer | Arrow keys, or A and D | Slide your left thumb |
| Gas | Up or W | Hold Gas |
| Brake | Down or S | Brake |
| Drift | Hold Space in a bend | Roll your thumb from Gas to Drift |
| Power-up | E | Use |
| Pass it to a teammate | F | Pass |

"Automatic gas" and "Steering help" in Settings make it easier for younger racers.

## Competitive mode

- Teams depend on how many people play: 2 v 2 for four, 3 v 3 for five or six, 4 v 4 for seven or eight. 2 v 2 v 2 and 2 v 2 v 2 v 2 are there to pick too. Computer drivers fill empty seats.
- Every place earns points, and the team with the most points wins.
- A power-up you pass to a teammate arrives stronger. It can't be passed on again.
- Passing, hitting rivals and driving close behind a teammate fill the teamwork meter. A full meter gives the whole team a boost and a shield. On the volcano, the teammate who is furthest back picks one of two changes to the track instead: a new road that opens for their team first, or extra trouble on the main road.
- A campaign adds up the points over all four tracks. The best teams go on the high score board, which the host keeps in `.zoomberry-rally/scores.json` in the home folder.

The numbers behind all of this are at the top of `src/shared/teams.js`.

## Work on it

```sh
npm install
npm start        # build, then host on this laptop and open the game
npm test         # computer drivers race every track
npm run pack     # rebuild the play folder
```

- `src/shared`: driving, tracks, rivals, power-ups and race rules. The same code runs in the page and on the host.
- `src/client`: 3D scenes, menus, sound and controls, built on Three.js.
- `server`: the laptop host.
- `blender`: the scripts and `.blend` files behind every model. The exported models are in `public/models`.
- `tools`: build and check scripts. The ones that open a browser look for Chrome in `/usr/bin/google-chrome`, or wherever `CHROME` points.

All characters, karts, tracks and music are original. Open source parts and their licences are listed in `play/Licences.txt`.
