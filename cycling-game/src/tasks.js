// Everything there is to do in Kesar Bay, as data. A task is a list of steps; game.js knows how to play each kind of step.
// go: reach a point · talk: a conversation with somebody of the cast · have: be in a kind of vehicle · fight · lose: shake off the police · crates: pick things up · metro: ride to a station · race · fare / patient / fire: the city jobs
export const CAST = { mira: { n: 'Mira', k: 3, hue: .1, x: 5.9, y: 16, yaw: -1.4 }, bell: { n: 'Mr. Bell', k: 2, hue: .1, x: 8, y: -112, yaw: 2 }, dev: { n: 'Dev', k: 1, hue: .1, x: -117, y: 727, yaw: .5 }, asha: { n: 'Asha', k: 4, hue: .1, x: -424, y: -432, yaw: 2.4 }, rook: { n: 'Rook', k: 7, hue: .9, x: 126, y: 436, yaw: 1.5 } };
export const STORY = [
  { id: 's1', n: 'The letter', who: 'mira', pay: 120, about: 'Mira runs the smallest courier shop in the city. She needs a rider.', steps: [
    { t: 'talk', who: 'mira', say: [['Mira', 'Is that your cycle? Good. I am Mira, and I run the smallest courier shop in Kesar Bay.'], ['Mira', 'My rider left this morning. Take this letter to Mr. Bell on the Arch square. He hates waiting.'], ['You', 'What is in it?'], ['Mira', 'An old photo of a lamp. Go!']] },
    { t: 'go', x: 1.8, y: -108, r: 4, text: 'Take the letter to the Arch square', time: 150 },
    { t: 'talk', who: 'bell', say: [['Mr. Bell', 'The golden lamp of Lantern Pier! I thought nobody remembered.'], ['Mr. Bell', 'It lit the whole bay. One night, forty years ago, it was gone. Three pieces, three hiding places.'], ['Mr. Bell', 'Ask Dev on Lantern Square. He sings about it every evening.']] }] },
  { id: 's2', n: 'Under the city', who: 'mira', pay: 180, about: 'Take the metro to Lantern Square and find Dev.', steps: [
    { t: 'talk', who: 'mira', say: [['Mira', 'A lamp in three pieces? Now that is a delivery.'], ['Mira', 'Do not take a car. Lantern Square is always jammed. The metro station is two streets east.']] },
    { t: 'go', x: 120.5, y: 259.4, r: 3.2, text: 'Walk to the metro station Old Street', metro: 'Old Street' },
    { t: 'metro', to: 'Lantern Square', text: 'Take a train towards Airport. Get off at Lantern Square' },
    { t: 'talk', who: 'dev', say: [['Dev', 'You came for the lamp song? Sit, sit. No? Fine, the short version.'], ['Dev', 'The base of the lamp was hidden in a crate at the docks. I had the crate number in my guitar case.'], ['You', 'Had?'], ['Dev', 'Three dock hands took the case last night. They sit by the containers and laugh at my songs.']] }] },
  { id: 's3', n: 'Dockside', who: 'dev', pay: 350, about: 'Get the guitar case back from the docks.', steps: [
    { t: 'talk', who: 'dev', say: [['Dev', 'The docks are across the river. Take something with an engine.'], ['Dev', 'They will not give it back if you ask nicely. Punch, block, dodge. You know how.']] },
    { t: 'go', x: 1040, y: -290, r: 9, text: 'Go to the docks across the river' },
    { t: 'fight', n: 3, x: 1040, y: -282, text: 'Get the guitar case back' },
    { t: 'crates', pts: [[1040, -276]], r: 2.4, text: 'Pick up the guitar case' },
    { t: 'lose', n: 40, text: 'Somebody called the police. Lose them' },
    { t: 'talk', who: 'dev', say: [['Dev', 'My case! And the number is still in it. Crate 7, thrown into the water long ago.'], ['Dev', 'Asha at the marina knows every wave out there. She will lend you a boat.']] }] },
  { id: 's4', n: 'What the tide left', who: 'asha', pay: 400, about: 'Three crates float off the marina. One of them holds the base of the lamp.', steps: [
    { t: 'talk', who: 'asha', say: [['Asha', 'Crate 7? The tide brought three crates in this week. All of them out there, all of them wet.'], ['Asha', 'Take a boat from the jetty. Slowly near the pier, please.']] },
    { t: 'have', k: ['boat'], text: 'Take a boat at the jetty', at: [-430, -470] },
    { t: 'crates', pts: [[-330, -560], [-180, -640], [-40, -600]], r: 9, water: 1, text: 'Fish out the crates' },
    { t: 'go', x: -424, y: -496, r: 16, text: 'Bring the crates to the jetty', water: 1 },
    { t: 'talk', who: 'asha', say: [['Asha', 'There it is, the base! Look at that brass.'], ['Asha', 'The glass went to a man called Rook. He races cars near the Wedge building, and he never gives anything away.']] }] },
  { id: 's5', n: 'Rook’s rules', who: 'rook', pay: 600, about: 'Beat Rook on the road and win the glass of the lamp.', steps: [
    { t: 'talk', who: 'rook', say: [['Rook', 'The glass? It is my good luck charm. You want it, you race me for it.'], ['Rook', 'Over the bridge and back. Any car you like. First one home wins.']] },
    { t: 'have', k: 'car', text: 'Get into a car' }, { t: 'go', x: 115, y: 541, r: 9, slow: 1, text: 'Drive to the start line' },
    { t: 'race', route: [[115, 541], [445, 541], [1020, 541], [1130, 541], [1130, 415], [1240, 541], [1020, 541], [335, 541], [225, 640], [115, 541]], rivals: [['suv', [.02, .02, .025], 1.0]], win: 1, text: 'Beat Rook' },
    { t: 'lose', n: 30, text: 'Racing is not allowed here. Lose the police' }, { t: 'talk', who: 'rook', say: [['Rook', 'Nobody ever beat me. Take the glass. My luck was getting old anyway.'], ['Rook', 'You still need the flame. It has to be lit at the pier, from above. That is how the old keeper did it.']] }] },
  { id: 's6', n: 'Golden hour', who: 'mira', pay: 1500, about: 'Bring the lamp home to Lantern Pier.', steps: [
    { t: 'talk', who: 'mira', say: [['Mira', 'You have all of it? Forty years, and it fits together in one minute.'], ['Mira', 'There is a helicopter at the heliport by the river. Fly the lamp to the end of the pier. The whole city will watch.']] },
    { t: 'have', k: ['heli'], text: 'Take the helicopter at the heliport', at: [-577, 424] },
    { t: 'go', x: 67, y: -560, r: 26, text: 'Fly the lamp to the end of Lantern Pier', air: 1 }, { t: 'end' }] },
];
export const JOBS = [
  { id: 'd1', k: 'delivery', n: 'Morning papers', x: -119.4, y: 706, pay: 70, about: 'Four doors, one bag. Any vehicle, the cycle is fine.', drops: 4, d: [90, 260], pace: 4.6 },
  { id: 'd2', k: 'delivery', n: 'Hot lunch', x: 1190, y: 172, pay: 110, about: 'Three lunches from the market. They must arrive warm.', drops: 3, d: [180, 420], pace: 8 },
  { id: 'd3', k: 'delivery', n: 'Dock freight', x: 1040, y: -290, pay: 240, about: 'A full truck from the docks to three shops.', drops: 3, d: [350, 900], pace: 8.5, have: ['truck'] },
  { id: 'taxi', k: 'taxi', n: 'Taxi driver', x: 12, y: 664, pay: 45, about: 'Pick people up, drive them well, earn a tip. Ends when you leave the taxi.', have: ['sedan_taxi'] },
  { id: 'ambu', k: 'ambulance', n: 'Ambulance crew', x: 268, y: 155, pay: 130, about: 'Somebody is hurt. Reach them and bring them to hospital in time.', have: ['ambulance'] },
  { id: 'fire', k: 'fire', n: 'Fire crew', x: 139, y: 301, pay: 220, about: 'A house is burning. Stop close by and hold Water.', have: ['firetruck'] },
  { id: 'r1', k: 'race', n: 'Old city loop', x: 0, y: 372, pay: 150, about: 'On the cycle, against the clock.', have: 'cycle', route: [[3, 372], [115, 372], [115, 541], [3, 541], [3, 372]], gold: 105, silver: 135, bronze: 170 },
  { id: 'r2', k: 'race', n: 'Island Grand Prix', x: 225, y: 700, pay: 500, about: 'Four cars, one lap of the island.', have: 'car', route: [[225, 640], [225, 541], [225, 306.5], [225, -46], [115, -46], [-115, -46], [-225, -46], [-225, 306.5], [-225, 541], [-225, 745], [115, 745], [225, 745], [225, 640]], rivals: [['sedan', [.42, .02, .015], .96], ['suv', [.02, .06, .20], .90], ['hatch', [.50, .32, .02], .86]] },
  { id: 'r3', k: 'race', n: 'Bridge dash', x: 340, y: 541, pay: 260, about: 'On a motorbike, over the river and back.', have: 'moto', route: [[335, 541], [445, 541], [1020, 541], [1130, 541], [1020, 541], [335, 541]], gold: 62, silver: 78, bronze: 100 },
  { id: 'r4', k: 'race', n: 'Harbour sprint', x: -422, y: -428, pay: 300, about: 'By boat round the pier.', have: ['boat'], at: [-430, -470], water: 1, route: [[-430, -500], [-250, -560], [-60, -640], [67, -700], [200, -640], [60, -540], [-200, -520], [-430, -500]], gold: 85, silver: 110, bronze: 150 },
];
export const CARS = [['scooter', 'Scooter', 500], ['hatch', 'Small car', 900], ['moto', 'Street scrambler', 1100, 'Mustard yellow'], ['sedan', 'Family car', 1400], ['van', 'Van', 1800], ['suv', 'Big car', 2200], ['sport', 'Sport racer', 2600, 'White, blue and red'], ['truck', 'Truck', 4200], ['shola', 'Shola RS coupe', 3800, 'Silver-grey, full cabin'], ['toofan', 'Toofan C sport coupe', 4600, 'Grey-green, black roof'], ['parbat', 'Parbat 7 family SUV', 4400, 'White, seven seats'], ['chattan', 'Chattan X4 off-roader', 4900, 'Matt grey-brown, gold wheels'], ['garjan', 'Garjan 7 muscle car', 5400, 'Silver-grey, black stripes'], ['lehar', 'Lehar S sports car', 6200, 'White, black pillars'], ['chandni', 'Chandni GT', 6800, 'Silver, black roof'], ['hyper', 'Hyperbike', 5200, 'Black and neon green'], ['bus', 'City bus', 6000]];
export const PAINTS = [['Red', [.42, .02, .015]], ['Blue', [.02, .06, .22]], ['Black', [.018, .018, .02]], ['White', [.72, .72, .70]], ['Orange', [.55, .19, .02]], ['Green', [.03, .16, .09]]];
export const WEAR = { hood: ['Hoodie', 60, [['Black', null], ['Grey', [.20, .20, .21]], ['Navy', [.020, .035, .11]], ['Wine', [.17, .012, .022]], ['Olive', [.085, .095, .035]], ['Saffron', [.60, .22, .02]], ['Teal', [.012, .14, .15]], ['Cream', [.56, .50, .39]]]], jean: ['Jeans', 40, [['Blue', null], ['Black', [.022, .022, .026]], ['Light blue', [.22, .32, .46]], ['Sand', [.36, .27, .16]], ['Grey', [.16, .16, .17]]]], tee: ['T-shirt', 25, [['Blue grey', null], ['White', [.70, .70, .68]], ['Red', [.45, .03, .03]], ['Yellow', [.62, .42, .04]], ['Black', [.02, .02, .022]]]], shoe: ['Shoes', 50, [['Black', null], ['White', [.72, .72, .70]], ['Brown', [.22, .10, .04]], ['Red', [.45, .03, .03]]]] };
export const SHOPS = [{ id: 'cars', k: 'shop', n: 'Saffron Motors', x: 145, y: 535.6, act: 'Shop' }, { id: 'wear', k: 'wear', n: 'Thread & Lantern', x: -104, y: 716, act: 'Clothes' }, { id: 'wear2', k: 'wear', n: 'Thread, Market', x: 1178, y: 176, act: 'Clothes' }];
// golden tops: twenty small spinning tops hidden about the city [x, y, height to look for the floor from]
export const TOPS = [[6.5, 40], [-6.5, 330], [0, -62], [14, -128], [-40, 400], [-222, 168], [115, 420], [310, -176], [67, -640], [-430, -480], [200, -452], [-577, 440], [-560, 230], [-1000, 430], [-1085, 560], [1185, 180], [1364, -170], [1240, 360], [115, 230, -8.4], [-115, 692, -8.4]];
