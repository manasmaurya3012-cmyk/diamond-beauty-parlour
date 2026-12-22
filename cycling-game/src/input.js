// Touch buttons (multi-touch, slides between buttons) + keyboard for a desktop check.
export const keys = { pedal: 0, brake: 0, left: 0, right: 0, wheelie: 0 };
const ids = { bP: 'pedal', bB: 'brake', bL: 'left', bR: 'right', bW: 'wheelie' }, live = new Map();
function sync() { const s = new Set(live.values()); for (const id in ids) { const on = s.has(id) || kb.has(ids[id]); keys[ids[id]] = on ? 1 : 0; document.getElementById(id).classList.toggle('on', on); } }
const kb = new Set(), map = { ArrowUp: 'pedal', KeyW: 'pedal', ArrowDown: 'brake', KeyS: 'brake', ArrowLeft: 'left', KeyA: 'left', ArrowRight: 'right', KeyD: 'right', Space: 'wheelie' };
export function initInput() {
  const pads = document.querySelectorAll('.pad'); const at = (e) => document.elementFromPoint(e.clientX, e.clientY)?.closest?.('.b')?.id;
  pads.forEach((p) => p.addEventListener('pointerdown', (e) => { const id = at(e); if (!id) return; e.preventDefault(); live.set(e.pointerId, id); sync(); }));
  addEventListener('pointermove', (e) => { if (!live.has(e.pointerId)) return; const id = at(e); if (id && ids[id]) { live.set(e.pointerId, id); sync(); } });
  for (const t of ['pointerup', 'pointercancel']) addEventListener(t, (e) => { if (live.delete(e.pointerId)) sync(); });
  addEventListener('blur', () => { live.clear(); kb.clear(); sync(); }); addEventListener('contextmenu', (e) => e.preventDefault());
  addEventListener('keydown', (e) => { if (map[e.code]) { kb.add(map[e.code]); sync(); e.preventDefault(); } }); addEventListener('keyup', (e) => { if (map[e.code]) { kb.delete(map[e.code]); sync(); } });
}
