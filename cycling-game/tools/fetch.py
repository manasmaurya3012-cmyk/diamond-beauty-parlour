"""Download the CC0 Poly Haven assets the game uses. Everything is CC0: https://polyhaven.com/license"""
import json, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
S = os.environ.get('SCRATCH', '/tmp/claude-0/s/123585003516/scratchpad') + '/ph/'
TEX = 'cobblestone_floor_08 concrete_pavement red_brick red_brick_03 brick_wall_006 whitewashed_brick white_sandstone_blocks_02 concrete_wall_008 granite_wall worn_asphalt plastered_wall_04 wood_floor_deck brushed_concrete concrete_floor_worn_001 rough_linen denim_fabric brown_leather knitted_fleece bark_platanus rusty_painted_metal painted_plaster_wall beige_wall_001 dark_wooden_planks bitumen marble_01 painted_metal_shutter granite_tile'.split()
MOD = 'fire_hydrant street_lamp_01 metal_trash_can trashbag planter_box_01 planter_box_03 potted_plant_01 potted_plant_02 potted_plant_04 shrub_03 outdoor_table_chair_set_01 standing_chalkboard_01 utility_box_02 water_manhole_cover wooden_crate_01 covered_car painted_wooden_bench plastic_crate_01 periwinkle_plant planter_pot_clay wooden_bookshelf_worn book_encyclopedia_set_01 croissant wooden_display_shelves_01 CoffeeCart_01 hanging_industrial_lamp ceramic_vase_01 ceramic_vase_03 WoodenTable_01 wine_bottles_01 sofa_02 cardboard_box_01 calathea_orbifolia_01 flower_gazania food_apple_01 wooden_bowl_01 steel_frame_shelves_01 painted_wooden_cabinet pachira_aquatica_01 anthurium_botany_01'.split()
def get(u, p):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    if os.path.exists(p) and os.path.getsize(p): return
    r = subprocess.run(['curl', '-sf', '-m', '120', '--retry', '2', '-H', 'User-Agent: cycling-game-build', u, '-o', p])
    if r.returncode: print('MISS', u)
def info(a):
    get(f'https://api.polyhaven.com/files/{a}', S + f'info/{a}.json')
    try: return json.load(open(S + f'info/{a}.json'))
    except Exception as e: print('no info', a); return None
jobs = []
def tex(a):
    d = info(a)
    if not d: return
    if 'Diffuse' not in d: print('no tex', a); return
    for k, n in (('Diffuse', 'diff'), ('nor_gl', 'nor'), ('Rough', 'rough'), ('Displacement', 'disp')):
        if k in d:
            r = '1k' if k != 'x' else '2k'; f = d[k][r]; f = f.get('jpg') or f.get('png'); jobs.append((f['url'], S + f'tex/{a}_{n}.jpg'))
def mod(a):
    d = info(a)
    if not d or 'gltf' not in d: print('no gltf', a); return
    g = d['gltf']['1k']['gltf']; jobs.append((g['url'], S + f'mod/{a}/{a}.gltf'))
    for p, f in g['include'].items(): jobs.append((f['url'], S + f'mod/{a}/{p}'))
with ThreadPoolExecutor(8) as ex: list(ex.map(tex, TEX)); list(ex.map(mod, MOD)); list(ex.map(lambda j: get(*j), jobs))
get('https://dl.polyhaven.org/file/ph-assets/HDRIs/hdr/4k/table_mountain_2_puresky_4k.hdr', S + 'hdr/sky4k.hdr')
print(len(jobs), 'files')
