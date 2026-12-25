# Golden Hour Ride: progress

Last update: 25 December 2026. Branch: `claude/eager-ride-026df3`

Game `cycling-game/` folder me hai. Parlour ki website ki files ko is kaam me nahi chheda gaya. Game chalane ka tareeka aur har file ka kaam `README.md` me likha hai.

## Khadi gaadiyan, cycle, din-raat, barf (25 Dec 2026) – HO GAYA
- **User ki maang (9 baatein):** cycle saath na aaye, wahi rahe jahan chhodi; spawn wala group (3 bike, scooter, car) hatao; gaadiyan poore map par parking lot aur sadak kinare, kabhi lane / footpath / deewar / paani me nahi; bahut zyada (normal car sabse zyada, bike, scooter, cycle, taxi, van, bus); 7 detail wali cars zyada tar airport par; oonchi imaraton ke paas zyada scooter; sab chalne layak, sirf paas wali load; ek din-raat = 30 asli minute; barf bilkul nahi.
- **`src/lots.js`** (123 parking lot, data) `tools/lots.cjs` se bana (map badle to dobara chalao). **`src/parking.js`**: `clearing(P)` ghaas/ped/lamp hataata hai, `settle(P)` gaadiyan rakhta hai > `P.cars`, `P.bikes`, `P.cycles`, `P.parks`. `CAR` / `W` = kis kism ki kitni, `quiet` = sadak kinara kitna bhara, `high()` = oonchi imarat (60 m+), `luxe()` = 7 detail wali cars (30 airport par, 8 baaki jagah). `city.js` lot ka asphalt aur lines banata hai (`M.lot`), `map.js` naksha par.
- **Ginti:** lagbhag 8,800 car/van/bus/truck, 3,600 bike aur scooter, 1,300 cycle (pehle 6,700 car, 20 ke aas-paas bike, 1 cycle).
- **Lag na ho:** `cars.hood`, `motos.near`, `cycles.near` = sirf paas wali gaadiyan har frame dekhi jaati hain (15-20 m chalne par list nayi). Bike, scooter, cycle ki door ki halki shape `assets/bikefar.json` (`tools/bikefar.cjs`). 25-30 m ke bahar takraav band.
- **`src/cycles.js`:** ek hi asli cycle (`bike.js`) hai, baaki tasveer (instances). Kisi par baitho to `take()` dono ki jagah badal deta hai, isliye har cycle wahi rehti hai jahan chhodi. `main.js go()` ab cycle ko nahi hilata. Jagah save hoti hai (`s.bike`). Nayi game me cycle shuru ki gali me 44 m aage baayein.
- **`walk.js squeeze()`:** kataar me khadi do-pahiya par peeche se jaakar baithta hai.
- **Shuru ki gali:** hatayi 2 cars ki pakki parchhai `lm_sun.webp` / `lm_amb.webp` se mitayi.
- **Din-raat `sky.js`:** `LONG = 1800` second (din ~13.5 min, sunset aur raat ~16.5 min). **Barf:** `WEATHER`, shader, `uSnow`, sab hata diya; purane save me barf ho to saaf mausam.
- **Naap (yahan, asli phone par NAHI):** CPU 4x dheema, sadak, median ms/frame pehle > ab: High 30.8 > 33.2, Medium 26.3 > 22.5, Low 27.2 > 23.5. Triangle (street, Low): 516k > 473k; draw call 296 > 269.
- **Tests:** naye `tools/parked.cjs place` (12,000+ gaadi, 0 galat jagah), `tools/parked.cjs use N seed` (102 gaadiyan chala kar dekhi, sab chali), `tools/keep.cjs` (cycle, 30 minute, barf). Purane: water 0 (things, life, alarm), traffic 0 takkar, heli2 59/59, soak 0, walls camera 0, touch, phone, bay, world theek.
- **Wapas jaane ke liye:** git tag `backup-before-parked-vehicles` (commit `47bdafd`), artifact version `1798190106-5eb8` (ab live: `1798193470-8d80`).

## Lag aur raat ki imaratein (25 Dec 2026) – HO GAYA
- **User ki maang:** (1) lag: asli wajah dhoondho, Low / Medium / High graphics auto-detect ke saath, phone par 45+ fps. (2) Raat me imaratein ek jaisi aur bindiyon wali thi: asli landmark jaise alag shape, crown, roshni; khidkiyan manzil aur kamron ke hisaab se. Asli logo nahi. Reference photo repo me nahi.
- **Lag ki wajah:** texture memory 620 MB, 400+ draw call, har frame khadi cheezon ka data dobara bhejna, imarat ka ek jhatke me banna, aasman sabke neeche poora draw hona.
- **`src/quality.js`:** `TIERS` low/med/high (picture size, msaa, shadow, bloom, log (people), gaadiyan, door-paas), shader me `QL` 0/1/2 (`rich(material)`), `guess()` = chip ka naam se level (phone par auto me High kabhi nahi, Low ya Medium), `Keeper` = 47 fps se kam par pehle chhoti picture, phir agla level, 56+ par wapas badi picture. Setting: Settings me sabse upar "Graphics" (save hoti hai).
- **`src/squeeze.js`:** phone par texture graphics chip par hi ETC2 me pack (`&pack=1` / `0` se zabardasti). 620 MB > Medium 195, Low 163.
- **Baaki:** `pools.js` sirf badla hua data bhejta hai; door ke log har 2-3 frame me hilte hain; `houses.js work()` imarat ko kai frame me banata hai; `arch.js geo2` door ki halki list (`g.keep = 1` = yeh tukda door se bhi rahe, mast/spire par zaroori); `glow.js` Low/Medium par door ki battiyan kam; aasman aur samundar aakhir me.
- **`src/towers.js`:** 20 kism ke tower (`t_sun`, `t_clock`, `t_braced` ...). `crowns()` 58 m se oonchi imaraton ko baant-ta hai, padosi alag. Khidki `arch.js lits()`. `solid()` / `slope()` = gol, tikone, tirchhe tower ka thos hissa pattiyon me.
- **Naap (yahan software renderer, asli phone par NAHI naapa):** CPU 4x dheema, sadak par, median ms/frame: pehle 36.1, ab High 36.5 / Medium 27.0 / Low 25.8. Frame ka drawing kaam (street): pehle 1318k triangle / 460 call; ab High 1176k / 409, Medium 963k / 388, Low 515k / 296. Poora frame avenue: 347 ms > 231 Medium > 145 Low.
- **Tests:** water 0 (things, life, alarm); heli2 chhat 59/59; walls camera 0, body 2 (pehle bhi 2); solid city dikhe-par-thos-nahi 0.07% (pehle 0.00), adrishya 0.88% (pehle 0.21, zyada tar chhat ke kinare); traffic 0 takkar; bay, world, phone, touch, soak theek. `walls.cjs` ab aasman chhupa kar dekhta hai.
- **Wapas jaane ke liye:** git tag `backup-before-lag-and-night-fix` (commit `8a3b2c5`), artifact version `1798172186-6f0e` (ab live: `1798190106-5eb8`).

## Port, dock aur factory, poora ilaka (25 Dec 2026) – HO GAYA
- **User ki maang:** sirf bay, port, factory sudhaaro (naksha wahi, 45+ fps, asli logo nahi). Pehle ek dock section dikhaya, OK mila, phir baaki sab banaya. Reference photo repo me kabhi nahi.
- **Files:** `yard.js` = kya kahan: `SHIPS` (2 quay par, 1 langar par), `HOME` (crane), `LOOPS` (truck ke 2 chakkar), `FENCE`, `PARK` (trailer), `LOTS` (10 factory plot: tank, pipe, lattice, chimney, gas ke gole, silo, flare, workshop), `DOCKING` (godaam ke darwaze). `portkit.js` = shapes; `portmat.js` = material; `port.js` = sab jodta aur chalata hai. Texture `assets/port/` (270 KB) `tools/port_tex.py` se. Naya plot = `LOTS` me ek line.
- **Chalta kya hai:** 5 crane ship se dabba utha kar truck par, aur bhare truck se ship par (6thi ki baanh upar); 12 truck, 2 stacker, 6 forklift; 3 ship, 4 tug, 3 yacht hilte hain, rassi saath me; flare ki aag, dhuan. Crane khisakne par collider `World.drop` se badalte hain. RTG (yard crane) khade rehte hain.
- **Purana hataya:** `bayview.js` ke purane dabbe, crane, ship, tank. Docks ki badi yacht paas se nayi `motorYacht`.
- **Bhaar kaise kam:** `Port.patches()` = jagah ke tukde, har tukda sirf paas aane par detail me; factory plot 220 m (plant 380 m) ke baad halke roop me.
- **Jaanch:** 20 minute ka crane/truck test 0 takkar; `water.cjs` things/life/alarm 0; `solid.cjs` port+factory: dikhe-par-thos-nahi 0; `traffic.cjs 15 port` 0 takkar; `walls.cjs 0 1 60 all` camera 0, body 1 (60 jagah me, pehle bhi 1); `bay.cjs`, `world.cjs` chale. `solid.cjs` ke `crane/RTG ki baanh` wale "invisible" theek hain (upar se patli jaali).
- **Bhaar** (port ke 10 nazaare, pehle > ab): 0.53-1.46 M > 0.62-1.71 M triangle, 128-441 > 175-508 call; raat me sabse zyada 1.84 M / 549. Business Bay (sabse bhaari jagah) 1.98 M / 503, wahi. Asli phone par fps nahi naapa.
- **Wapas jaane ke liye:** commit `3367fe6` (sirf ek section) ya `3de5580` (port se pehle), artifact version `1798141984-c4e2` (ab live: `1798172186-6f0e`).

## Asli American imaratein, poora sheher (24 Dec 2026) – HO GAYA
- User ki maang: lotus, dome aur ajeeb sajawat hatao; sheher New York / Miami / Chicago jaisa. Chhat par sirf paani ki tanki, AC, antenna, helipad, parapet. Naksha nahi badla. 8 sample par OK mila, phir poore map par lagaya.
- **Design:** `src/models.js` (glass, deco, grid, brown, flats, miami, resort, ware) aur `src/types.js` (`slab` ke 6 roop, `villa` ke 4 roop, sabke door wale halke roop `LITE`). Har design `fn(g, b, l)`: l 0 = door, 1 = paas; `.vol(b)` = dabbe `[x0, y0, x1, y1, neeche, munder ki choti, chalne wali chhat]`; `.signs(b)` = naam.
- **Kaunsi imarat kahan:** `src/dress.js` (`dress(P)` plan() ke baad): dweep ke hisaab se model, rang, khidki. Paas-door badalna `src/houses.js` (door wale 230 m ke tile me jude). Material `src/arch.js` (`K.SHOP` = dukaan ke andar ka nazara).
- **Hataya:** crown, skin, rangeen nokdaar chhatein, dome, lantern, Harbour Eye ki pattiyan aur ring, lighthouse ki flame. Harbour Eye ab seedha concrete observation tower, lighthouse safed-laal.
- **Purane dhaanche par (19):** naam wali khaas jagah, tirchi (flatiron) imarat, helipad wali. **Nahi chheda:** Rangoli Wheel, Jyoti Bridge, stadium, airport, Lantern Pier. `src/city.js` me dome / lantern ka purana code pada hai par koi imarat use nahi karti.
- **Tests:** water 0; heli2 chhat 59/59; solid: city me dikhe-par-thos-nahi 0.01%, port 0; walls camera 0; traffic 0 takkar; phone, bay, world theek.
- **Bhaar** (pehle > ab, triangles / draw calls): avenue 1.77 M / 581 > 1.81 M / 602; downtown 1.42 M / 276 > 1.54 M / 312; Business Bay 1.84 M / 457 > 1.97 M / 497; beach 1.03 M / 254 > 1.09 M / 275. Chalte waqt sabse lamba jhatka 109 ms > 29 ms. Asli phone par fps nahi naapa.
- **Wapas jaane ke liye:** commit `8f49797`, artifact version `1798133837-6284` (ab live: `1798141984-c4e2`). Reference photo repo me nahi hain.

## Paani par kuch nahi: ek zameen-naksha (24 Dec 2026) – HO GAYA
- **Asli wajah:** `src/bayview.js` ka `coast()` 2.5-3.5 km door 900 khaali dabbe aur 3400 battiyan seedha scene me daalta tha, plan ki list ke bahar. Purane tests sirf plan dekhte the, isliye har baar bach gaya. Doosri: 83 tairti battiyan (block ke chaukor kinare se).
- **Niyam `src/land.js`:** sab spawner isi se poochhte hain. `may(x, y, kind)`, `gatePlan` (plan() ka aakhri kaam), `gate` (list), `dry`/`dryAt` (put/stamp in places, bayview, metro), `solid` (World.guard), `ashore` (gaadi, bike, log, janwar). Paani ke upar wali cheez ko `userData.sea` = bridge, pier, boat, air, glow ya light likhna zaroori. Nayi plan list ko `LISTS`/`BAY` me naam do, warna test fail.
- **Test:** `node tools/water.cjs [things life alarm]` (port 8123 par server): poora scene paas-door, copies, deewarein, sadak, battiyan, minimap, chalta game. 0 hona chahiye, warna exit 1. `alarm` jaan-boojh kar paani me dabba daalta hai.
- **Badla:** buoys hataye; crane ki baanh upar mudi; pier ke 3 dukaan aur chhota jhoola beach par (-1149, 658); lighthouse 18 m andar (158, -1546); mission `s4` ke crate chhoti naav me; paani me imarat ki parchhai door par khidki ke dhabbe nahi banati.
- **Purani baat, ab bhi hai:** `life.cjs` ka aakhri step (kutta saath aata hai) 10.9 m par atakta hai; `e2e3c12` me bhi wahi.
- **Wapas jaane ke liye:** commit `e2e3c12`, artifact version `1798117235-f8eb`.

## ABHI KI HAALAT (sabse pehle yeh padho)

**Branch:** `claude/eager-ride-026df3` (sirf isi par push; pehle ka kaam `claude/keen-ptolemy-cjha1q` par tha, woh sab isme hai; pull request tabhi jab user kahe). Cars se pehle ka backup: commit `1980fc8`.

**Cars (ho gaya).** User ne 7 apni design ki, bahut detail wali gaadiyan maangi hain. Niyam: pehle EK gaadi poori, 3 photo dikhao (bahar, darwaza khula, andar), user ke OK ke baad hi baaki 6. **Shola ki OK mil gayi, baaki 6 bhi ban kar game me hain.** Ab user ki raay ka intezaar.

**Naya kaam (23 Dec 2026): khaadi aur sunset – HO GAYA, user ko 3 sunset me se ek chunna hai** (1 Violet harbour = abhi default, 2 Golden rose, 3 Ember blue). Isse pehle ka backup: commit `b149435` aur artifact version `1798042050-626b`.
- **Data `src/bay.js`** (jagah, sadkein, pul, dock, tower ki list), **shapes aur roshni `src/bayview.js`**: Nilam Container Port, Sindoor Point (~75 tower), Motia Marina, Rangoli Wheel, Diya Lighthouse, Jyoti Bridge (cable pul) aur 3 chhote pul, Harbour Eye (118 m, lift aur photo deck), Sanjh Terrace (chhat, lift). Sab hamare apne design.
- **Sunset ke rang `src/sky.js` > `DUSKS`** (5 rang neeche se upar, dhundh, badal). Setting `S.dusk` 0/1/2: phone > Settings > "Sunset sky". 18:20 se 20:00 tak ghadi 0.4 speed par chalti hai, isliye poora din lagbhag 1 minute lamba.
- **Roshni:** `dots` = hazaaron chhoti lights ek draw call me; `runs` = paani par lambi parchhaiyan ek draw call me; `litMat` = jo khud chamakta hai; `flood` = floodlight wali cheezein.
- Door ka nakli kinara (`coast()`) 24 Dec ko poora HATA diya. Hawa ke plane aur helicopter se takraav nahi hota.
- Boats `src/harbour.js`, raaste `src/routes.js` (f ferry, b barge, t tug, y yacht, m motor boat).
- **Tests:** `tools/bay.cjs [folder]` (sadak, pul, dock, lift, photo, boat), neeche naye map wale.
- Bhaar (triangles / draw calls): shuru ki gali 1.58 M / 462 (pehle 1.56 M / 450); khaadi ki taraf 0.64 M / 254 (pehle 0.35 M / 128); sheher upar se 1.39 M / 303 (pehle 1.37 M / 287). Asli phone par fps abhi nahi naapa.

**6 dweep wala naya map (24 Dec 2026) – HO GAYA.** User ki drawing aur unke OK kiye hue plan (`design/islands/map.jpg`) ke hisaab se. Isse pehle ka backup: commit `6a29882`, artifact version `1798046725-1eae`.
- **Dweep:** 1 Sunehri Beach (ret, ghar, palm, Lantern Pier), 2 Airport, 3 Kesar City (purana downtown apni jagah), 4 Nilam Port + business tower + stadium + market, 5 Rangoli Park (jhoola, jheel), 6 Motia Marina + Diya Lighthouse. **6 pul:** Sunehri, Udaan, Jyoti, Rangoli, Motia, Nilam. Metro: 11 station, Beach > City > Airport > City > Port.
- **Data kaise banta hai:** `design/islands/newmap.json` > `tools/isles.py` (shapely chahiye) > `src/isles.js` (kinare, sadak, block, plot, ghaas). `src/coast.js` = zameen/paani, kinare se doori, pul, dock, pier, `Frame` (tirchi cheez ko plan par rakhna). `src/bay.js` = kis dweep par kya khada hai. `src/bayview.js`, `src/places.js` = shapes. `src/ways.js` = traffic ki lane (modh wali sadak bhi). `tools/boats.mjs` > `src/routes.js` = naavon ke raaste.
- Purani saved game chalti hai: paisa, kahani, gaadiyan rehti hain; jagah shuru wali gali, aur race r2-r4 ke best time saaf (raaste badle) – `load()` in `src/game.js`, `map: 6`.
- **Tests (24 Dec, sab theek):** `bay.cjs` (6 pul dono taraf gaadi se, 9 dock, 2 lift, 6 speedboat, 16 naav 4 minute), `traffic.cjs` 15 jagah (0 takkar), `solid.cjs 3 x0,x1,y0,y1`, `walls.cjs 0 2 100 all`, `heli2.cjs`, `phone.cjs`, `life.cjs`, `soak.cjs`, `world.cjs`, metro ke 7 safar, 2 race rivals ke saath poori. Imarat paani me: 0.
- **Bhaar** (13 random chaurahe, triangles / draw calls): beech ka 0.66 M / 264 (pehle 0.58 M / 233), sabse bhaari 1.13 M / 412 (pehle 1.27 M / 428). Load utna hi. Asli phone par fps abhi nahi naapa.
- Jaan-boojh kar: port ke ghaat par railing nahi (crane). Dweepon ke bahar har taraf khaali samundar hai.
- Khula sawaal: 3 sunset me se default kaunsa (abhi 1).

### User ki pasand
- Har design apna (original): koi asli brand, naam, logo, number plate ya kisi game ki nakal nahi. User ki photos sirf style ke liye; repo me nahi daalni.
- Phone par 45+ fps. (User ka phone ~80 fps deta tha, cars se pehle.)
- Jawab chhoti, aasan Hinglish me.
- Jo maanga hai sirf wahi badlo, jo chal raha hai woh na toote. Kuch bhaari ho ya chhoot jaaye to saaf batao, chupchaap chhota mat karo.
- Badi cheez ka pehle ek namoona dikhao, OK ke baad baaki. Screenshot se test, phir link update.
- Free CC0 / CC-BY model theek hon to lo aur credit do, warna Blender me banao.
- Parlour ki website ki files ko mat chhedo.

### Ho gaya
- Poora open-world game (Part 1-8), mausam/din-raat, imaratein, paani, helicopter, 3 motorbikes, raat ki roshni: neeche ke hisson me.
- **Gaadi 1 "SHOLA RS"** (silver-grey wide-body retro coupe) game me chalti hai:
  - chal kar darwaze tak jaana, kholna, baithna, band karna, aur Exit par ulta; tang jagah par doosri taraf se ya "No room to open the door here";
  - 3D cabin: seats, dashboard, ghoomta steering, chalta speedometer, chhota map, 3 sheeshe, steering par haath;
  - C / camera button se andar-bahar, andar swipe se dekhna;
  - Gas, Brake/reverse, steering, headlights (H), indicators (Z / X), Horn; sheesha, paint ki chamak, pahiye, suspension, dents aur toota sheesha;
  - start wali gali me khadi hai, sheher me kuch parked, aur showroom me 3800 ki.

- **Gaadi 2-7** (sab apna design, har ek ka apna cabin, meter, map, sheeshe, khulta darwaza, raat ki lights):

| No. | Naam | Kaisi | Showroom | 0-27 m/s |
|---|---|---|---|---|
| 2 | TOOFAN C | grey-green sport coupe, do khadi grille | 4600 | 4.7 s |
| 3 | PARBAT 7 | badi safed family SUV, 3 row | 4400 | 7.2 s |
| 4 | LEHAR S | curvy safed sports car, laal cabin | 6200 | 3.8 s |
| 5 | GARJAN 7 | muscle car, 4 gol lamp, do scoop, kaali patti | 5400 | 4.0 s |
| 6 | CHATTAN X4 | boxy off-road SUV, matte grey-brown | 4900 | 8.2 s |
| 7 | CHANDNI GT | silver grand tourer, lamba bonnet, bhoora cabin | 6800 | 4.1 s |

  Har ek sheher me 14-16 jagah parked bhi hai.
- **Load:** shuruaat me sirf Shola aati hai; baaki 6 (~23 MB) khel shuru hone ke baad ek-ek karke peeche se aati hain (`fetchCars` in `src/main.js`), kharidi hui pehle. Tab tak unki jagah aam sedan khadi rehti hai aur player ke 90 m se door hone par badalti hai (`settleIn` in `src/cars.js`).
- **Purana bug theek:** chali hui gaadi me dobara baithne par game use naav samajh kar atak sakta tha (`act()` me `target.k`), Shola me bhi tha.

### Baaki hai (isi kram me)
1. User se 6 nayi gaadiyon par raay lena.
2. Asli phone par fps: bahar aur andar (C) dono. Andar 45 se kam ho to sheeshe halke karo.

### Pata hui kamiyan (known bugs)
- Ek parked Chattan (-188, -294) me ek taraf se chadhna nahi hota ("Something is in the way"); doosri taraf se hota hai.
- Pehle ~10 s (dheeme net par zyada) nayi gaadiyon ki jagah aam sedan dikhti hai.
- **Andar ka view bhaari hai:** software test me frame ~700 ms, purani car ke andar ~460 ms (bahar se dono barabar, ~585). Kharcha zyada tar sheeshon ka hai (har teesre frame par bante hain, Lite me band). Asli phone par fps **nahi** naapa, isliye 45+ abhi pakka nahi.
- Darwaza test me haath/ghutne ki haddi 1-4 cm darwaze ke tal ko chhooti hai (khulte aur bahar se band karte waqt); photos me aar-paar nahi dikha.
- Ek baar (seed 7, purana test) parked car me 2.8 cm ghusi.
- `tools/walls.cjs`: 4 jagah khiladi kisi cheez ko chhuta hai (`body: 4`), 1 jagah camera deewar ke paas; pichhle commit me bhi itna hi tha.
- Dhoop-chhaon ke kinare par paint par halke dots kabhi dikh sakte hain.
- Awaazein (engine, darwaza, horn) kaan se nahi suni gayin.
- Player ka chehra aur baal: saamne ki saaf photo chahiye.

### Gaadi ka code
- `tools/car.py` (saanjha) + `tools/car_shola.py` -> `assets/shola.gltf.json` (1.1 lakh tris sab hisse milakar, 3.6 MB). Banana: `cd tools; python -W ignore car.py shola` (Python jisme `bpy` ho, ~8 s), phir `tools/sizes.sh`.
- `src/carlook.js`: `LOOKS`, `DRIVES` (chalane ka ehsaas), `CarLook` (paint, sheesha, halke model, dents), `Cockpit` (meter, map, sheeshe). `src/enter.js`: chadhna-utarna. Baaki jod `src/cars.js`, `src/main.js` me.
- Gaadi 2-7 `tools/car_kit.py` (saanjha: shell, chhat, darwaze, seats, cabin, pahiye, lamp) par bani hain; `car.py <naam>` se hi banti hain. Lamp ki roshni ki gehrai kit khud body se naapta hai.
- Nayi gaadi: `tools/car_<naam>.py`, `LOOKS` me naam, `DRIVES` me entry, `src/main.js` me load, `src/tasks.js` CARS me.
- Test: `node tools/soak.cjs shola 60 1`, `tools/walls.cjs`, `tools/traffic.cjs`, `tools/phone.cjs`. `tools/cartest/` me `tools/see.cjs` ke liye JS tukde hain: `helpers.js` pehle, phir `clearance.js` (darwaza aur sharir ki doori) ya `sides.js` (har taraf se chadhna).
- **Theek hua (`src/enter.js`):** (1) darwaze ke paas sarakte waqt jhukaav 18° -> 11° (aam chaal ~15°): `walkTo` ab pairon ko sharir ki raftaar batata hai, shuruaat narm. (2) `board()` ab chalne se pehle raasta jaanchta hai (aage se, peeche se, phir doosra darwaza) aur atakne par ~1 s me chhod deta hai; pehle apni hi khadi cycle se takra kar 17 s atakta tha.
- Lamba raasta (ghoom kar doosra darwaza, phir seat badalna) ~10.4 s leta hai, isliye `soak.cjs` me chadhne ki had 10 se 15 s ki.
- Hue tests: 103 parked Shola par 320/321 baar chadhna-utarna (1 baar cycle + tang jagah, 2.8 s me mana); soak seed 1, 2, 107 saaf; garage repair (14 -> 100), baarish/barf ki phisalan, paani me doobna, chadhte-utarte 6 stage par teleport, showroom se kharidna aur phone se bulana ok; traffic takkar 0, phone land+port ok, har taraf se chadhna-utarna ok.
- Gaadi 2-7 ke tests (software browser): `cartest/board.cjs` har kism ki sab parked gaadiyan, dono taraf: 1 chhod kar sab ok; `soak.cjs` 45-60 s har gaadi: deewar me ghusna 0, atakna 0; `cartest/drive.cjs` raftaar/brake; `cartest/later.cjs` peeche se load; `traffic.cjs` takkar 0; `phone.cjs` land + port ok. Pehle ke soak ke "miss" test ki apni cycle se the, ab test cycle hata deta hai.
- Free models: cabin aur khulte darwaze wala theek CC0/CC-BY model bina login nahi mila, isliye Blender me khud banaya. Credit dene layak koi bahar ka car model nahi laga.

## Bada upgrade: open-world action game

**Backup:** upgrade se pehle ka poora game commit `6d4e3a8` me hai (GitHub par). Wapas jaana ho: `git checkout 6d4e3a8 -- cycling-game`. Artifact link par bhi purana version history me hai.

**Tareeka:** ek-ek hissa banta hai, screenshot se test hota hai, commit aur push hota hai, phir link update hota hai.

### Mere apne ideas (pehle yahan likhe, phir banenge)

1. **Raasta dikhane wali line (GPS):** phone ke map par jagah chuno, minimap par sadkon se hoke raasta dikhe.
2. **Railing tod kar paani me girna:** tez gaadi railing tod sakti hai, gaadi doobti hai, player tair kar nikalta hai.
3. **Imarat ki chhat par helicopter utaarna.**
4. **Khoye hue 20 sunehre lattu (golden tops)** poore sheher me chhupe, har ek par paisa.
5. **Mausam ka asar:** baarish aur barf me gaadi zyada phisalti hai.
6. **Roz ka mausam apne aap badle.** (Settings se mausam aur time ke button user ke kehne par hata diye gaye.)
7. **Bheed ka dar:** ladai ya tez gaadi dekh kar log bhaagte hain.
8. **Chadhna aur koodna (vault):** kam oonchi deewar, railing ya gaadi ke upar se Jump dabakar nikal sakte ho; paani se jetty par bhi chadh sakte ho.
9. **Gawah (witness):** koi dekhega tabhi police ko phone jaata hai. Sunsaan jagah par police nahi aati.
10. **4 star par police ka helicopter,** jo upar se peecha karta hai. Chhat ya pul ke neeche chhupo.
11. **Samundar me sheher ki parchhai** bina doosri baar poora sheher banaye (phone par halka).
12. **Metro police se chhupne ki jagah:** zameen ke neeche police ko pata nahi chalta tum kahan ho.
13. **Trains asli time-table par chalti hain:** poori line par ek saath lagbhag 26 train, har station par har 45 second me ek. Board par sahi second dikhte hain. Aakhri station par train ghoom kar wapas aati hai.
14. **Phone se apni gaadi mangwana:** khareedi hui gaadi "Bring it here" dabane par paas ki sadak par aa jaati hai.
15. **Kapde pehen kar dekhna:** dukaan me rang chunte hi player par dikhta hai, paisa baad me.
16. **Gaadi se hi kaam shuru:** taxi, ambulance ya fire truck me baitho to "Job" button aata hai.
17. **Baat karte waqt camera dono ko dikhata hai,** aur kahani ke aakhir me samundar par aatishbaazi.
18. **Khane se taakat:** stall par khana khareedo, player haath me lekar khata hai aur health badhti hai.
19. **Gaane wale ko paisa do** to log taali bajate hain; unka gaana paas jaane par tez sunai deta hai (asli stereo).
20. **Kutte ko pyaar karo** to woh thodi der tumhare peeche chalta hai. Billi paas aane par bhaag jaati hai. Kabootar udte hain.
21. **Radio ke 4 station,** saare gaane game khud banata hai (koi copyright gaana nahi). Gaadi me apne aap chalta hai, paidal phone se.
22. **Photo mode me asli camera jaisa:** game rukta hai, camera ghumao, zoom, roshni aur rang badlo, photo phone ki gallery (game ke andar) me rahe.
23. **Baarish ki awaaz aur bijli ke baad garaj,** jitni door bijli utni der baad.

### Checklist

Nishaan: `[ ]` baaki, `[~]` kuch hua, `[x]` ho gaya aur test hua.

| # | Kaam | Haal |
|---|---|---|
| 1 | Din-raat, taare, chaand, jalti khidkiyan, lamp, headlight; din-raat apne aap | [x] |
| 1 | Baarish, kohra, barf | [x] |
| 1 | Asli samundar: lehrein, parchhai, kshitij tak | [x] |
| 2 | Bada sheher: Times Square jaisa chauraha, nadi, lamba pul, highway, port, beach, pier, railing, naav, panchhi | [x] |
| 2 | Police station, hospital, fire station, petrol pump, garage, showroom, bank, school, stadium, airport, parking, bazaar | [x] |
| 2 | Tukdon me loading (chunk), door ki cheezein halki | [x] |
| 3 | Motorbike, scooter, bus, truck, police car, ambulance, fire truck, naav, helicopter | [x] |
| 3 | Dent, toota kaanch aur light, girta bumper, dhuan; cycle mudna aur rider girna; garage repair | [x] |
| 4 | Tairna, baithna, mukka, laat, block, dodge | [x] |
| 4 | Log wapas ladte hain, health bar, khoon nahi | [x] |
| 4 | 1-5 star, police paidal aur gaadi me, chhupna; hospital aur police station par wapas | [x] |
| 5 | Metro: seedhi, gate, platform, board, announcement, train me baithna aur utarna | [x] |
| 6 | Paisa, missions (delivery, taxi, ambulance, aag bujhana, race, kahani), gaadi aur kapde khareedna | [x] |
| 6 | Phone (map, missions), menu, pause, settings, auto-save | [x] |
| 7 | Khane ke stall, bench, radio, photo mode, gaane wale, paaltu jaanwar | [x] |
| 8 | Poora test aur phone ke liye halka karna (asli phone ki FPS abhi nahi napi) | [~] |

### Buildings, raat, samundar - poora sheher (23 Dec 2026)

- **"Checkerboard" ki wajah:** (1) door ki tasveer me khidki ka mask dhundhla hota tha aur shader us par haan/na lagata tha; (2) raat me shader door ki khidkiyon ko 2-4-8 ke jhund me jodta tha aur sheeshe wali imaraton me 3-3 khidkiyan ek rang ki thi. Dono hata diye.
- **Ab:** `src/windows.js` = har style ki khidki ke asli naap (`WIN`). Shader (`city.js`, `strip()`) hisaab se nikaalta hai ki pixel me kitna sheesha hai: na blocks, na jhilmilahat. Paas me kamre (`ROOM`, arch.js), sheeshe wale tower me aasman/sheher ki parchhai (`cityMirror`).
- **Asli ubhaar** (`Relief`): chaukhat, sill, lintel, patti, AC, camera ke 50 m me, instanced, har 4 m par naya (~0.4 ms). Door ki imarat par bhi chhajja, belt, parapet, chhat ka kamra, mast.
- **Raat:** daftar floor ke hisaab se, ghar 2-3 khidki ke flat; `NIGHT` = chaand + sadak ki halki roshni deewar par; `City.warn` = laal hawai batti.
- **Samundar:** `FARLAND`/`farCity` (nadi paar ke jhoothe dibbe) hata diye. Uttar me paani me chhed tha (beach ki gehrai ka hisaab, sea.js), band. Zameen = teen tapu `P.lands`.
- Naya wall style jodo to `windows.js` me `W` aur `KIT` dono me line daalo.

### Helicopter ki takkar (23 Dec 2026)

- **Wajah:** ~9,000 ped/lamp/khambe, ~1,000 deewarein aur glass tower ke collider me height thi hi nahi (= aasman tak). Upar se helicopter ka gola 4.6 m chauda tha, aur phansne par code use wapas rakh kar speed 0 kar deta tha. Limit 300 m thi, tower 494 m ka hai.
- **Ab:** har collider ki asli oonchai (`h`, `lo/hi`, ya `top`); paidal ke liye `top` 3 m tak hamesha thos. `World.air/tip/lid` (physics.js) sirf udne wali cheezon ke liye. `HULL` (craft.js) = body + poonch + pankha, alag oonchai par. `Craft.touch/clear/hover`: takkar par sirf deewar ki taraf wali speed jaati hai. `CEIL` 900 m.
- `city.js`: `gear()` (chhat ka saamaan, tasveer aur collider ek hi list se), `high()` (glass spire 28 tukdon me, mast). Naya collider lagao to height zaroor do.
- **Jaanch:** `tools/heli.cjs` (seedhi udaanein), `tools/heli2.cjs` (tower, sadkein, chhat, deewar), `tools/solid.cjs` (jo dikhta hai vs jo thos hai, poora sheher), `tools/colliders.js` (debug boxes, game me nahi hai).

### Nayi buildings (sample block, 22 Dec 2026)

**Halat:** sirf EK block naya hai (x -218..-121, y 310..534: Lantern Lane + pathar ka tower) aur glass spire. Baaki sheher purana hai. **User ki "OK" ke baad hi** poore sheher par lagana hai, LOD ke saath, 30+ fps.

- `src/arch.js`: naksha banane ka kit (`Arch`: `wall`, `win`, `escape`, `roof`, `top`) aur ek hi shader: dhansi khidki ke peeche kamra (`roomAt`), sheeshe me aasman aur saamne ki imaratein (`cityMirror`), raat ki roshni. `K` = satah ki kism.
- `src/houses.js`: `STYLE` (15 tarah ke ghar), `shop()` (andar ka kamra asli shape me), `house()`, `tower()`, `spire()`, `Houses` (door 1 saada, 70 m ke andar poora).
- `src/lane.js`: block ka data. `src/light.js`: is block par sirf apne ghar parchhai daalte hain, warna dhoop kabhi nahi pahunchti.
- `tools/signs.py` -> `assets/city/signs.webp` (sab naam banaye hue hain).
- Naap: poora block paas se 5.5 lakh, door se 2.1 lakh triangle; gali me kul 10.7 lakh (purani gali 11.2 lakh). Ek cell banane me 30-75 ms, tower 146 ms: poore sheher se pehle ise tukdon me banana hai.
- Wapas jaana ho to: git tag `backup-before-buildings` (sirf is container me), commit `git log` me "Automatic 8 minute day".

### Din-raat aur mausam (22 Dec 2026 ka badlav)

- Sab `src/sky.js` me. Poora din = 30 asli minute (25 Dec se, pehle 8): `pace()` 5:12 se 17:36 tak ~13.5 minute (sunrise ke saath), baaki sunset aur raat.
- Chaand ki apni disha hai (`uMoonD`): `RISE` 18:12 par poorab se, dakshin se hokar, `SET` 6:06 par pashchim me. Sirf ghane badal use chhupate hain (`cover` .80 se .95).
- Mausam: `Sky.next()` agla mausam aur kitni der chunta hai (saaf sabse zyada, phir badal, baarish, kohra; barf 25 Dec ko hata di). Pehle badal aate hain, phir baarish.
- Test ke liye `game.S.cycle = false` ghadi aur mausam rokta hai, `game.S.hour` aur `game.S.weather` set kar sakte ho. Yeh menu me nahi hain.

### Part 2 kahan hai (code)

- `src/far.js`: naye ilaakon ka data (East bank, airport, pul, beach, khaas imaratein). `src/places.js`: unki shakal (pul, pier, port, stadium, airport, boards). `src/harbour.js`: ferry, naav, gull, kabootar. `src/cells.js`: chunk loading. `src/build.js`: modelling ke chhote auzaar.
- `src/physics.js` ab oonchai samajhta hai: pul ke upar aur neeche alag, chhat par khade ho sakte ho. Metro bhi isi par banegi.
- Test: `node tools/world.cjs` (dono pul gaadi se, pier, jetty, beach paidal).

### Part 3 kahan hai (code)

- `src/vehicles.js`: bus, truck, fire truck, motorbike, scooter, helicopter ki shakal aur unki painting. `src/moto.js`: motorbike aur scooter chalana. `src/craft.js`: naav aur helicopter. `src/fx.js`: dhuan, chingari, chheente, girte tukde, dent.
- `src/cars.js`: takkar, damage, dhakka, railing todna, paani me doobna, siren. Gaadi garage ke peele ghere me 1.8 second rukne par theek hoti hai.
- `src/walk.js`: `fall` aur `tumble` (girna aur uthna). `src/bike.js`: `bend` (mudi hui wheel).
- Naav: marina ki jetty (-430,-472). Helicopter: heliport (-577,424), hospital ki chhat, airport.
- Test: `tools/soak.cjs` me `bus` bhi chalta hai; `tools/traffic.cjs` lambi gaadiyon ko bhi naapta hai.

### Part 4 kahan hai (code)

- `src/fight.js`: player ke mukke, laat, block, dodge, health. `src/actors.js`: jo log apni marzi se chalte hain (ladna, bhaagna, girna, uthna, police ki vardi). `src/law.js`: jurm, gawah, star, police ki gaadi ka raasta, giraftari, helicopter.
- `src/walk.js`: `stroke` (tairna), `ledge`/`climb` (chadhna), `sit`/`seated` (baithna; bench aur metro dono ke liye), `ground` (oonchai se girna). `src/hero.js`: `swimTargets`.
- `src/people.js` aur `src/peds.js`: `take(p)` bheed ke ek insaan ko poora actor banata hai, `scare()` sab ko bhagata hai.
- `src/main.js`: `out()` aur `wake()` (hospital ya police station par wapas), `hud()` (health, star, sar ke upar bar), `steal()` (gaadi chheenna).
- Keys: J mukka, K laat, L block, I dodge, Space jump.

### Part 5 kahan hai (code)

- `src/line.js`: 11 station, patri ka raasta, time-table (`when`). `stations(P)` sadak me seedhi ki jagah banata hai. `src/metro.js`: station, tunnel aur train ki shakal, unki roshni, gate, daravaze, sawari, announcement, zameen ke neeche ka camera.
- Player train me ho to `me.cabin` bhara hota hai; tab physics ki jagah `Metro.inside()` chalta hai. Bahar `Metro.outside()` train ko thos rakhta hai.
- `src/main.js`: `under()` neeche jaate hi sheher ko draw karna band karta hai (layer 1), isliye metro phone par halki hai (30-70 draw calls).
- Test: `node tools/metro.cjs 200 1 "Beach"` (apne aap ghoomta, chadhta, baithta, utarta hai).

### Part 6 kahan hai (code)

- `src/tasks.js`: sab kuch data me: kahani ke 6 adhyay (Mira, Mr. Bell, Dev, Asha, Rook aur khoya hua sunehra lamp), 10 kaam, gaadiyon aur kapdon ke daam, dukaanein, 20 sunehre lattu. Naya kaam jodna ho to yahin jodo.
- `src/game.js`: class `Game`: paisa, `start(task)`, har step ka `on_<naam>` aur `do_<naam>` (go, talk, have, fight, lose, crates, metro, race, fare, patient, fire, end), save/load (`localStorage`, key `kesar-bay-1`), roshni ke gol nishaan, lattu, gaadi mangwana (`bring`, `call`).
- `src/route.js`: sadkon par sabse chhota rasta (GPS), kinaare rukne ki jagah (`curb`), koi bhi jagah (`some`).
- `src/ui.js`: upar ki line aur timer, baatcheet, phone (Map, Jobs, My vehicles, Settings), gaadi aur kapdon ki dukaan. Phone khulne par game rukta hai.
- `src/law.js` `steer()`: police aur race ki gaadiyan ek hi tarah chalti hain. `src/hero.js` `wear`: hoodie, jeans, T-shirt, joote ka rang shader me badalta hai.
- Test: `node tools/phone.cjs OUTDIR land|port` (baat, map, slider, save, Continue asli touch se).

### Part 7 kahan hai (code)

- `src/life.js`: khane ke stall (`FOOD`, `ITEM`), gaane wale (`BANDS`), aur khiladi ke haathon ke kaam (`gesture`, `over`: khana, kutte ko sehlana, photo ke pose). `settle()` bheed banne se pehle chalta hai.
- `src/music.js`: poora sangeet yahin banta hai, koi gaana file nahi hai. `STATIONS` = 4 radio station, `STREET` = sadak wale gaane. `src/audio.js` me baarish, bijli, hawa, lehrein, panchhi, jhingur, kutta, billi.
- `src/pets.js`: kutte (6 tarah) aur billi (3 tarah), asli baalon jaisi parat, 4 pair ka chalna, patta (leash). Sehlane par kutta saath chalta hai.
- `src/photo.js`: camera, look, pose, zoom, gallery (IndexedDB, 30 photo). "Save to phone" sirf wahan dikhta hai jahan page `downloads` de.
- Test: `node tools/life.cjs OUTDIR land|port` (asli touch), `node tools/music.cjs` (gaane ka level).

### Jo bhaari hai (saaf baat)

- **Save sirf isi phone aur isi browser me rehta hai.** Browser ka data mitane par save bhi mit jayega. Kahani ka adhyay beech me chhoda to woh adhyay shuru se hoga.
- **Taxi ka sawaari ya mareez gaadi ke andar baitha nahi dikhta,** paas aakar gaadi me chala jata hai. Police aur race me ek saath 3 se zyada race gaadiyan nahi hain.

- **Metro ke log train me chadhte-utarte nahi.** Kuch log platform par khade rehte hain aur kuch train me baithe hote hain. Awaaz wali announcement phone ki apni awaaz se hoti hai; jis phone me woh nahi hai wahan sirf likha dikhega.

- **Bandook nahi hai.** Ladai sirf haath-pair se hai; police 4 star par taser chalati hai.
- **Ek waqt me zyada se zyada 7 police wale aur 5 police gaadiyan.** Isse zyada phone par bhaari padega. Paani par police ki naav nahi hai, wahan sirf helicopter peecha karta hai.

- **Ek waqt me 10 gaadiyon par hi dent rehte hain.** Usse zyada hone par sabse purani wali phir seedhi ho jaati hai.
- **Sheher ka naksha 3.1 km x 1.8 km hai:** beech ka island, East bank, airport. Uttar, aur sabse door ke kinare sirf dikhte hain; wahan ja nahi sakte. Poora asli New York phone par nahi chalega.
- **Imaraton ke andar abhi nahi ja sakte** (hospital, bank, school, stadium ke bahar tak; stadium ka maidan khula hai).
- **Jaanwar ek waqt me thode hi hote hain** (khiladi ke aas-paas), aur baal sirf 9 metre ke andar dikhte hain. Isse zyada phone par bhaari hai.
- **Haath ki chaaron ungliyan ek saath mudti hain**, isliye V (peace) nishaan nahi ban sakta; uski jagah thumbs up hai.
- **Suraj ki disha poore din ek hi rehti hai.** Roshni ka rang, tezi aur aasman badalta hai, par parchhai ghoomti nahi. Purani gali ki roshni Blender me pehle se bani hai aur hilti dhoop phone ke liye bahut bhaari hai.
- **Player ki nayi photo nahi mili.** Is message ki chaaron photo sheher ki thin. Player pehle wali photo se bana hua hi hai.

## Upgrade se pehle ka kaam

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
| Door ki gaadiyan halki, kamzor phone par game khud halka hota hai, baalon ki chamak aur side fade | `6d4e3a8` |

## Aakhri test ke nateeje (Part 8, 22 Dec 2026)

Yeh sab computer ke browser par hue, asli phone par nahi. Asli phone ki FPS abhi tak nahi napi.

| Test | Nateeja |
|---|---|
| Traffic, 11 jagah, 25-40 second (`tools/traffic.cjs`) | 0 takkar, sabse paas 0.55 m |
| Camera deewar ke andar (`tools/walls.cjs`), 600 jagah | 0 baar. 2 jagah khiladi car ke sheeshe (mirror) se halka chhua |
| Cycle par chadhna, chalana, utarna (`tools/clip.cjs`) | sabse gehra 1 mm |
| Apne aap walk, cycle, sedan, SUV, hatch, van, taxi (`tools/soak.cjs`) | kahin nahi phansa, 0 galat |
| Touch buttons (`tools/touch.cjs`), teda aur seedha phone | 21 me se 21 |
| Phone, kahani, save (`tools/phone.cjs`), dono taraf | 12 me se 12 |
| Khana, radio, camera, gallery, kutta (`tools/life.cjs`), dono taraf | 20 me se 20 |
| Metro 60 second (`tools/metro.cjs`) | 0 galat |
| Races r1, r3, Rook ki race, kahani 2 ka metro | shuru se ant tak chale (khiladi ko script ne chalaya) |
| Dono pul, pier, beach (`tools/world.cjs`) | theek |
| Ek frame ka code / draw calls, 8 jagah | 0.8-1.6 ms / 111-370 |

Helicopter aur naav ka apne aap wala lamba test nahi hai (soak me yeh mode nahi hain); woh Part 3 me haath se test hue the.

## Kya galat tha (yaad rakhne layak)

- **Khadi cycle aur motorbike ke aar-paar chal sakte the**, aur unke paas upar dekhne par camera toot (NaN) jaata tha: `World.gap()` ko `shape` wali cheezon ka hisaab nahi aata tha. Ab aata hai, aur car lagne par cycle girti hai.
- **`me.put(x, z)`** z leta hai, `game.go(x, y)` naksha wala y. Khiladi ke haath ke target seene ki asli jagah se napne hain (`off` in `life.js`), kyunki khade hone ka animation sharir ko 17 cm aage rakhta hai.
- **Kaale dhabbe** `lm_sun.webp` se nahi, `lm_amb.webp` se the: light = "sab" minus "dhoop", aur patti ke neeche dono bake me noise tha. `tools/despeck.py` saaf karta hai. Light dobara bake ho to ise bhi dobara chalana hai.
- **`grid.png`** me parked gaadiyon ki jagah kaali thi, isliye gaadiyan kaali dikhti thin. Wahi script theek karta hai.
- **Purana traffic test** sirf gaadiyon ke beech ki doori dekhta tha, isliye takkar pakad nahi paata tha. Ab poora sharir napta hai.

## Baaki hai

- **Phone par FPS napna.** Lakshya 45+ hai. Kam FPS par game ab khud resolution, door ki cheezein, edge smoothing aur aakhir me "Lighter city" ghataata hai, par asli phone par dekhna zaroori hai.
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

## Naya helicopter (23 Dec 2026)
- Sirf helicopter badla. Free models dekhe: milta-julta model 4.6 lakh faces ka tha aur download ke liye login chahiye tha, isliye Blender me khud banaya: `tools/heli.py` -> `assets/heli.gltf.json` (31k tris), `heli.webp` (peela/kaala), `heli_p.webp` (police), `heli_m.webp` (chamak). Dobara banane par `assets/world.json` ke `sizes` bhi badlo.
- `src/heli.js`: `HeliKit` (sheesha, cockpit, blur wale blade, screens, searchlight) aur `Heli` (wheels, jhukaav, lights, 75 m ke baad halka model). `src/craft.js` udaan chalata hai; HULL, touch, clear aur controls wahi hain.
- Rotor dheere shuru hota hai: Up dabane ke ~3.3 s baad uthta hai ("Engine starting…"). Pahiye 15 m se neeche utarte waqt khulte hain.
- Searchlight sach me zameen/imaratein roshan karti hai (`uHp`, `uHd` in materials.js). Awaaz: `rotor()` in audio.js.
- Purana bug: airport wala helicopter band terminal ke andar tha; ab bahar apron par (-1200, 510).
- Marking "KESAR BAY AIR / KB 07" apni hai. Test: `tools/heli2.cjs tower,streets,roofs,walls` – 60/60 chhat landing, 24 udaan me tower ke aar-paar 0.
- Frame time (software) naya/purana: paas 389/417, udaan 418/414, cockpit 595/527, raat 531/494 ms. Asli phone par fps abhi naapna baaki.

## Nayi motorbikes (23 Dec 2026) – HO GAYA
- Teeno bikes game me: scrambler "DHOOL 350" (`moto`), sport racer "JHONKA 750" (`sport`), hyperbike "AANDHI X" (`hyper`). Naam, rang aur nishaan apne. Start wali gali me teeno ek saath khadi hain; sheher me baari-baari (~49 har ek); showroom me 1100 / 2600 / 5200.
- Dono superbike ka saanjha hissa `tools/moto_super.py` (engine, pahiye, fork, swing arm, `skin` = fairing ki chadar, `Livery` = paint, `wing`). Meta `fixed`: sheesha, mirror aur light body par, handle par nahi. Hyper ke bade wings `mirL/mirR` hain, isliye takkar me toot jaate hain. Shader kind 9 = carbon.
- Tyre ke neeche halki parchhai (`blob` in Motos.draw). Hyper ke paas frame time scrambler jaisa (554/566 peeche se, 596/600 first person, 520/532 raat; paanch bikes paas 650/531 ms, software).
- Test: 100 s ki tez sawari sport/hyper: phansna 0, NaN 0; walls 0, traffic 0, phone land+port ok, kharidna ok. Awaaz kaan se nahi suni, asli phone ka fps nahi naapa.
- Free models: Poly Haven me motorbike nahi; Sketchfab CC-BY wale asli brand ki nakal hain aur login maangte hain. Isliye Blender me khud: `tools/moto.py <naam>` + `tools/moto_<naam>.py` (saanjha hissa `tools/shapes.py`), ~10 s. Phir `tools/sizes.sh`.
- `src/motolook.js`: paint, dents, scratches, lamps, chain ki kadiyan, 12 m ke baad 7k tris ka halka model (paas 2 bikes poori). `src/moto.js`: KINDS (look, sound), suspension (`pose3`), stand, `beam` (headlight sadak par), `headless` (first person me apne haath). Nayi bike = nayi `tools/moto_x.py`, MOTOS me naam, KINDS me entry, tasks.js CARS.
- Awaaz: `motor()` in audio.js, teen engine taiyaar: single (scrambler), four (racer), blown (hyperbike).
- Frame time (software) naya/purana: peeche se 548–565/533, first person 621–641/514, raat 533–576/548, paanch bikes ke paas 590/492 ms. Asli phone par fps naapna baaki.

## Raat ki roshni imaraton par (23 Dec 2026)
- Sirf raat badli. Sab nayi roshni `uNight` se guna hoti hai; din ki photo purani jaisi hi (pixel farak 0.00–0.007 / 255, 9, 13 aur 16 baje).
- Crown: `night(b)` in `src/city.js` har oonchi imarat (56 m se upar sab, 40–56 m me ~45%) ko crown deta hai: patthar/eent = floodlight (kind 1), sheesha = upar ke roshan floor (kind 2), chhat ke kinare ki line (kind 3). Rang warm white, gold, cool blue, safed. Har vertex par 4 byte `_f` (Geo.crown), shader `CROWN`. Door aur paas ka version ek hi code hai. `windows.js` khidki ke frame par bhi wahi roshni daalta hai.
- Glass spire: `src/arch.js` CURTAIN `sp8` (roshan floor, har 20 floor par patti, chamakte kinare), `g.flood = [z, taakat, 1]` = thandi floodlight, lobby roshan, choti par safed + laal beacon (`warn`).
- Khidkiyan: poore floor ya lambi line me, alag chamak; door ka average zyada. `uLit` raat me .42 tak hi girta hai (pehle .30), subah 3 baje .24.
- Purani galti theek: `aT.a` interpolate hokar spire ki khidkiyon me chhote dots banata tha; ab `aSd` gol kiya hua.
- Frame time (software) nayi/purani: 519–602/543–593, 368–414/435–447, gali 560–661/536–580 ms = naap ke shor ke andar. Triangle aur draw call same.
