# Modelling guide for Zoomberry Rally

`kit.py` has the primitives (box, lathe, ball, cyl, torus, tube, loft, extrude, text), smooth sculpting (ell, cap, rbox, tor, path,
join, cut, sculpt with crisp painted `marks`), wheels, and `Asset`, which bakes ambient occlusion and writes `public/models/<name>.glb`.
`chars.py` `fennel()` and `karts.py` `citrus()` are the reference for quality and style. Read all three files before modelling.

- Needs the Blender 5.3 Python module (`pip install bpy`).
- Blender axes: Z up, front faces -Y, metres. Run with `python3 blender/<file>.py [names]` from the repo root.
  With names it rebuilds only those; with none it rebuilds all and writes an editable `.blend`.
- Preview: `node tools/shot.mjs shots/x.jpg modelA modelB` (contact sheet) or with a JSON spec
  `'{"items":[{"model":"kart_citrus"},{"model":"fennel","on":"seat"}],"views":[[35,16],[0,8],[90,6],[205,20]],"w":640,"h":480}'`
  (`views` are azimuth, elevation and an optional distance factor). Look at the picture from several sides, and fix what looks wrong.
- Look: chunky, rounded, glossy toy style; bold clean silhouettes; saturated colours; no textures. Everything original: nothing that resembles
  a character, kart, item or track from Nintendo or any other game or brand.
- Do not edit `kit.py`, `tools/`, or another person's file. Helpers go in your own file.
