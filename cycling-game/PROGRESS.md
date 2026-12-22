# Golden Hour Ride: progress

Last update: 22 December 2026. Branch: `claude/bold-maxwell-8vdcna`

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

## Aakhri test ke nateeje

Yeh test computer ke browser par hue, asli phone par nahi.

| Test | Nateeja |
|---|---|
| Camera ya player deewar ke andar (`tools/walls.cjs`, 220 jagah) | 0 baar |
| Pair khisakna, seedha chalna aur daudna (`tools/feet.cjs`) | 0.5 cm tak |
| Pair khisakna, mod par | 1.5 cm tak |
| Pair khisakna, daudte hue jump | 6.3 cm tak, ek-do frame |
| Cycle par chadhna, chalana, utarna (`tools/clip.cjs`) | sharir cycle me nahi ghusta |
| 60 second apne aap walk, cycle, car (`tools/soak.cjs`) | kuch bhi deewar me nahi phansa |
| Touch buttons, phone seedha aur teda (`tools/touch.cjs`) | sab theek |

## Baaki hai

- **Phone par FPS napna.** Lakshya 30+ hai. Kam aaye to Settings me "Lighter city" on karo, ya aur halka version banana hoga.
- **Chehra aur kareeb lana.** Photo chhoti aur dhundhli thi. Saamne se saaf photo mile to sudhar ho sakta hai.
- **Baal** bahut paas se game jaise lagte hain.
- **Footpath par kaale dhabbe** ek dukaan ke saamne (map par x -6, y -20 ke paas). Yeh bani hui light (`assets/lm_sun.webp`) se aate lagte hain, pakka jaanch karni hai.
- **Traffic:** ek test me do gaadiyan thodi der bahut paas aa gayi thin. Yeh purani dikkat hai.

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
7. The crowd in `assets/peds.gltf.json` was made before a face-slider bug in `tools/human.py` was fixed. Rebuilding it will change their faces slightly.
