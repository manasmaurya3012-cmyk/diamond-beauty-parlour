# Golden Hour Ride

First-person cycling game for a phone browser: one 300 m New York style street at golden hour. Plain Three.js page, no build step.

Run locally: `python3 -m http.server 8123` in this folder, then open `http://localhost:8123/`.

- `index.html`, `src/` – the game. `vendor/` – three.js and Tweakpane. `assets/` – everything the page loads.
- `tools/` – how the assets were made, in order: `fetch.py`, `alpha.py`, `tex.py`, `shops.py`, `atlas.py`, `street.py`, `trees.py`, `cars.py`, `props.py`, `bake.py`, `export_world.py`, `pedlod.py`, `pack.sh` (which also turns the models into `*.gltf.json`, because the page host does not serve `.glb`). They need Blender as a Python module (`pip install bpy`) and a scratch folder in `SCRATCH`.
- `tools/collide.py` turns the real street geometry into `assets/collide.json` (walls, poles, furniture, walking lines). `src/physics.js` is the collision code, `src/level.js` sets up the street with it. `tools/physics.cjs` rides a careless robot around and reports every overlap.
- `tools/play.cjs` takes phone-sized screenshots, `tools/touch.cjs` plays the page with real touch events (Playwright).

Light: sky, bounce and sun shadows are baked in Blender Cycles (textures for walls and ground, per vertex for small parts). The sun's highlight, the rider's shadow and pedestrians' shadows are live.

Dev address: `index.html?dev&z=60&x=0.7&v=6` starts at a given spot.

## Credits

- Textures, sky and street furniture: [Poly Haven](https://polyhaven.com), CC0.
- People: MakeHuman base mesh, clothes and skins, CC0.
- Cars, bicycle, hands' pose, buildings, trees, signs: made for this project. All shop and street names are invented.
- Sign fonts: Playfair Display, Abril Fatface, Josefin Sans, Cormorant Garamond, Oswald, Lobster, Bebas Neue, Alfa Slab One, Cinzel, Pacifico, Barlow Condensed (SIL Open Font License), used as drawn letters only.
- [three.js](https://threejs.org) and [Tweakpane](https://tweakpane.github.io/docs/), MIT.
