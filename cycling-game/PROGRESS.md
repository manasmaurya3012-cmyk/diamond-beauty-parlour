# Golden Hour Ride: progress

Last update: 22 December 2026. Branch: `claude/keen-ptolemy-cjha1q` (pehle ka kaam `claude/bold-maxwell-8vdcna` par tha, woh sab isme hai)

Game `cycling-game/` folder me hai. Parlour ki website ki files ko is kaam me nahi chheda gaya. Game chalane ka tareeka aur har file ka kaam `README.md` me likha hai.

## Ho gaya

| Kaam | Commit |
|---|---|
| Pehla game: ek gali, cycle, golden hour light | `9f2d845` |
| Pakki takkar (deewar, gaadi, khambe), reverse, cycle ka balance | `4ca20cc` |
| Paidal shuruaat, har car chala sakte ho, bada sheher, 3 badi imaratein, minimap, traffic lights | `a0d23d7` |
| Asli jaisa player, Jump button, cycle par chadhna-utarna, behtar light | `2c9f949` |
| Motion-capture walk, run aur jump; camera deewar me nahi jaata; deewaron ke asli texture | `9e94a4b` |
| Player ka chehra, baal, daadhi aur kapde photo jaise | `d96224f` |
| Purane gharon ki pichhli deewarein, narm eyebrows, muh ke paas ka nishaan theek | `5bea934` |
| Credits aur notes | `fe5fb34` |
| Footpath ke kaale dhabbe gaye, parked gaadiyan ab kaali nahi dikhtin, traffic aapas me nahi takraata | `aa3ea97` |
| Door ki gaadiyan halki, kamzor phone par game khud halka hota hai, baalon ki chamak aur side fade | isi ke baad wala commit |

## Aakhri test ke nateeje

Yeh test computer ke browser par hue, asli phone par nahi.

| Test | Nateeja |
|---|---|
| Traffic, 6 jagah, 2-2 minute (`tools/traffic.cjs`) | 0 takkar, sabse paas 0.83 m. Pehle mod par 1.9 m tak ghus jaati thin |
| Beech sadak chhodi hui gaadi | traffic 2 m peeche rukta hai |
| Camera ya player deewar ke andar (`tools/walls.cjs`) | 0 baar |
| Cycle par chadhna, chalana, utarna (`tools/clip.cjs`) | sharir cycle me nahi ghusta |
| 60 second apne aap walk, cycle, sedan, van (`tools/soak.cjs`) | kuch bhi deewar me nahi phansa |
| Touch buttons (`tools/touch.cjs`) | 21 me se 21 theek (phone seedha), teda bhi theek |
| Pair khisakna (`tools/feet.cjs`, is baar dobara nahi napa) | seedha 0.5 cm, mod 1.5 cm, daudte jump 6.3 cm |
| Triangles, avenue | 5.09 lakh se 3.83 lakh |

## Kya galat tha (yaad rakhne layak)

- **Kaale dhabbe** `lm_sun.webp` se nahi, `lm_amb.webp` se the: light = "sab" minus "dhoop", aur patti ke neeche dono bake me noise tha. `tools/despeck.py` saaf karta hai. Light dobara bake ho to ise bhi dobara chalana hai.
- **`grid.png`** me parked gaadiyon ki jagah kaali thi, isliye gaadiyan kaali dikhti thin. Wahi script theek karta hai.
- **Purana traffic test** sirf gaadiyon ke beech ki doori dekhta tha, isliye takkar pakad nahi paata tha. Ab poora sharir napta hai.

## Baaki hai

- **Phone par FPS napna.** Lakshya 30+ hai. Kam FPS par game ab khud resolution, door ki cheezein, edge smoothing aur aakhir me "Lighter city" ghataata hai, par asli phone par dekhna zaroori hai.
- **Chehra aur kareeb lana.** Photo chhoti aur dhundhli thi. Saamne se saaf photo mile to sudhar ho sakta hai.
- **Baal:** maathe ke paas ki lakeer abhi bhi thodi banawati lagti hai. Isme player dobara banana padega (Blender).

## Repo me kya nahi hai

- Player ki photo aur jagahon ki photos. Unhe jaan-boojh kar nahi daala.
- Game banane ka kachcha maal (Poly Haven textures, MakeHuman data, motion-capture file, Blender ki files, lagbhag 3.5 GB). Game **chalane** ke liye inki zaroorat nahi. Player, deewar ya sheher **dobara banane** ke liye chahiye.

## Dobara kaam shuru karne ke liye (developer notes)

1. In `cycling-game/`: `npm install`, then `python3 -m http.server 8123 --bind 127.0.0.1`. All test tools open that address and need Playwright with Chromium.
2. `SCRATCH` is the folder for raw material and in-between files; its default in the scripts is an old temporary path, so always set it. Blender runs as a Python module (`pip install bpy`).
3. Raw material: `tools/fetch.py` gets the Poly Haven files. The MakeHuman data is expected in `$SCRATCH/npm/ara3d-data/package/assets/` (npm package `ara3d-data`) and `base.obj` from the `makehumancommunity/makehuman` repository (path at the top of `tools/human.py`). The motion file goes to `$SCRATCH/mocap/cmu.h5` (address at the top of `tools/mocap.py`).
4. Player: `tools/hero.sh` (`cloth` also drapes the hoodie, `tex` only repaints). If the skeleton changes, run `tools/mocap.py` again.
5. After any change in `assets/`: `tools/sizes.sh`.
6. Pictures: `tools/see.cjs` anywhere, `tools/face.cjs` face, `tools/wallsheet.cjs` every kind of wall, `tools/record.cjs` walk, run and jump film.
7. After baking light again: `node tools/groundmask.mjs ground.f32 && python3 tools/despeck.py ground.f32` (run it once on the fresh files, not on already cleaned ones). After changing the cars: `node tools/carfar.mjs`. Then `tools/sizes.sh`.
8. The crowd in `assets/peds.gltf.json` was made before a face-slider bug in `tools/human.py` was fixed. Rebuilding it will change their faces slightly.
