# Golden Hour Ride

A phone-browser game in an invented New York style city at golden hour: walk, ride the bike, drive any car. Plain Three.js page, no build step.

What is done and what is left: `PROGRESS.md`.

Run locally: `python3 -m http.server 8123` in this folder, then open `http://localhost:8123/`.

- `index.html`, `src/` – the game. `vendor/` – three.js and Tweakpane. `assets/` – everything the page loads.
- `tools/` – how the assets were made, in order: `fetch.py`, `alpha.py`, `tex.py`, `shops.py`, `atlas.py`, `street.py`, `trees.py`, `cars.py`, `props.py`, `bake.py`, `export_world.py`, `pedlod.py`, `pack.sh` (which also turns the models into `*.gltf.json`, because the page host does not serve `.glb`). They need Blender as a Python module (`pip install bpy`) and a scratch folder in `SCRATCH`.
- `tools/collide.py` turns the real street geometry into `assets/collide.json` (walls, poles, furniture, walking lines). `src/physics.js` is the collision code, `src/level.js` sets up the whole map with it.
- City: `src/plan.js` lays out blocks, landmarks, roads and street things; `src/city.js` builds it in 380 m tiles; `src/light.js` works out its shade; `src/pools.js` draws repeated things. Its assets come from `tools/arch.py`, `kit.py`, `sky2.py`, `ground.py`, `facades.py`, `drive.py`.
- Map: six islands. `design/islands/newmap.json` is the plan, `tools/isles.py` (needs shapely) turns it into `src/isles.js` (shores, streets, blocks, lots). `src/coast.js` answers what is land or water and holds bridges, docks and pier; `src/bay.js` says what stands where; `src/bayview.js` and `src/places.js` build it; `src/ways.js` has the traffic lanes; `tools/boats.mjs` finds the boats' ways (`src/routes.js`). Tests: `tools/bay.cjs`, `world.cjs`, `solid.cjs`.
- Parked vehicles: `tools/lots.cjs` finds room for the car parks (`src/lots.js`), `src/parking.js` puts cars, motorbikes and cycles into them and along the kerbs, `src/cycles.js` keeps the cycles. `tools/parked.cjs` checks that none stands in a lane, on a footpath, in a wall or in the water and that they can be driven; `tools/keep.cjs` checks the cycle, the length of the day and that it never snows.
- Nothing stands in the sea. `src/land.js` is the one rule that everything placed in the world asks; `node tools/water.cjs` looks at the finished world and must find 0. A new list in the plan has to be named there.
- `tools/groundmask.mjs` and `tools/despeck.py` clean noise out of the baked light, `tools/carfar.mjs` makes the light version of cars far away (`assets/carfar.json`).
- The player: `tools/hero_man.py`, `hero_cloth.py`, `hero.py`, `hero_tex.py` (run in this order after the first) make a rigged man from MakeHuman CC0 data with a hoodie draped by Blender's cloth solver. `src/hero.js` moves him: hands and feet tied to the bike, getting on and off. Face sliders are in `tools/hero_face.json`.
- Walking, running and jumping: `tools/mocap.py` moves CMU motion capture onto the player's skeleton (`assets/moves.json`), `src/moves.js` blends it and locks the feet to the ground. `tools/feet.cjs` measures foot slip.
- `tools/walls.cjs` stands next to walls all over the map and checks that neither the camera nor the player gets into one. `tools/walltex.py` makes the wall materials.
- Metro: `src/line.js` has the stations, the track and the timetable; `src/metro.js` builds stations, tunnels and trains and carries the player. Test: `tools/metro.cjs`.
- Game: `src/tasks.js` holds the story, jobs, prices and shops as data; `src/game.js` plays them, keeps the money and saves to localStorage; `src/route.js` finds the way; `src/ui.js` is the HUD text, phone, shops and conversations. Test: `tools/phone.cjs`.
- `src/walk.js`, `src/bike.js`, `src/cars.js` are the three ways to move (`cars.js` also has traffic and lights), `src/people.js` the crowd.
- `tools/soak.cjs` walks, rides or drives a careless robot and reports every overlap, `tools/traffic.cjs` watches the traffic, `tools/compare.sh` puts the landmark photos next to the game, `tools/see.cjs` takes pictures from anywhere.
- `tools/hero.sh` rebuilds the player, `tools/sizes.sh` refreshes the loading bar's file sizes, `tools/face.cjs`, `tools/wallsheet.cjs` and `tools/record.cjs` take pictures of the face, every kind of wall, and a walk, run and jump film.
- `tools/clip.cjs` gets on, rides and gets off from every side and measures whether the player ever cuts into the bike.
- City life: `src/life.js` (food stalls, street musicians, eating, poses), `src/music.js` (all music is generated in the browser, no recordings), `src/pets.js` (dogs and cats), `src/photo.js` (camera and gallery). Tests: `tools/life.cjs`, `tools/music.cjs`.
- `tools/play.cjs` takes phone-sized screenshots, `tools/touch.cjs` plays the page with real touch events (Playwright).

Light: sky, bounce and sun shadows are baked in Blender Cycles (textures for walls and ground, per vertex for small parts). The sun's highlight and shadows close to the player are live. The rest of the city is lit in the shader from a shadow-height map.

Dev address: `index.html?dev` stops the clock; `window.game` moves it (see `tools/see.cjs`).

## Credits

- Textures, sky and street furniture: [Poly Haven](https://polyhaven.com), CC0.
- Ribbed metal wall and concrete wall of the new buildings: [Box Profile Metal Sheet](https://polyhaven.com/a/box_profile_metal_sheet) (Amal Kumar) and [Concrete Wall 009](https://polyhaven.com/a/concrete_wall_009) (Charlotte Baglioni), Poly Haven, CC0.
- People: MakeHuman base mesh, clothes and skins, CC0.
- Walking, running and jumping: motion data from [mocap.cs.cmu.edu](http://mocap.cs.cmu.edu) (created with funding from NSF EIA-0196217), in the version converted for Google DeepMind's dm_control (Apache-2.0).
- Cars, bicycle, hands' pose, buildings, trees, signs: made for this project. All shop and street names are invented.
- Quay concrete: "Concrete Floor Worn 001" by Dimitrios Savva (photography) and Rico Cilliers (processing), [Poly Haven](https://polyhaven.com), CC0. Container lettering, ships, cranes and shipping lines: made and named for this project.
- Sign fonts: Playfair Display, Abril Fatface, Josefin Sans, Cormorant Garamond, Oswald, Lobster, Bebas Neue, Alfa Slab One, Cinzel, Pacifico, Barlow Condensed (SIL Open Font License), used as drawn letters only.
- [three.js](https://threejs.org) and [Tweakpane](https://tweakpane.github.io/docs/), MIT.
