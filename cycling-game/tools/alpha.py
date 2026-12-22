"""Leaf opacity maps are separate files at Poly Haven: fetch them next to each model as alpha.jpg"""
import json, os, subprocess
S = os.environ.get('SCRATCH', '/tmp/claude-0/s/123585003516/scratchpad') + '/ph/'
for a in os.listdir(S + 'mod'):
    d = json.load(open(S + f'info/{a}.json'))
    for k in d:
        if 'alpha' in k.lower() or k == 'opacity':
            r = d[k].get('1k') or d[k]['2k']; f = r.get('jpg') or r['png']; o = S + f'mod/{a}/{"leaves_" if "leaves" in k else ""}alpha.' + f['url'].rsplit('.', 1)[1]
            if not os.path.exists(o): subprocess.run(['curl', '-sf', '-m', '60', '-H', 'User-Agent: cycling-game-build', f['url'], '-o', o])
            print(a, k, os.path.getsize(o))
