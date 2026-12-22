import { Pane } from 'tweakpane';
export function makePanel(el, S, apply, stats) {
  const p = new Pane({ container: el, title: 'Settings' }); const f = (t, o = true) => p.addFolder({ title: t, expanded: o });
  p.addBinding(stats, 'fps', { readonly: true, label: 'FPS now', format: (v) => v.toFixed(0) }); p.addBinding(S, 'showFps', { label: 'FPS on screen' }); p.addBinding(S, 'assist', { label: 'Steering help' });
  const l = f('Light', false); l.addBinding(S, 'exposure', { min: .4, max: 2.2, label: 'Exposure' }); l.addBinding(S, 'sun', { min: 0, max: 2, label: 'Sunlight' }); l.addBinding(S, 'fill', { min: .3, max: 2, label: 'Shadow light' }); l.addBinding(S, 'bloom', { min: 0, max: .8, label: 'Bloom' }); l.addBinding(S, 'wet', { min: 0, max: 1, label: 'Wet road' }); l.addBinding(S, 'haze', { min: 0, max: .006, step: .0001, label: 'Haze' });
  const s = f('Shadows', false); s.addBinding(S, 'shadows', { label: 'Live shadows' }); s.addBinding(S, 'shadowSize', { options: { '512': 512, '1024': 1024, '2048': 2048 }, label: 'Quality' });
  const c = f('Camera', false); c.addBinding(S, 'fov', { min: 40, max: 80, step: 1, label: 'FOV' }); c.addBinding(S, 'height', { min: 1.4, max: 2, label: 'Height' }); c.addBinding(S, 'tilt', { min: -.3, max: .15, label: 'Tilt' }); c.addBinding(S, 'bob', { min: 0, max: 2, label: 'Bob' }); c.addBinding(S, 'unit', { options: { mph: 'mph', 'km/h': 'km/h' }, label: 'Speed unit' });
  const q = f('Performance', false); q.addBinding(S, 'auto', { label: 'Auto quality' }); q.addBinding(S, 'scale', { min: .5, max: 2, step: .05, label: 'Resolution' }); q.addBinding(stats, 'tris', { readonly: true, label: 'Triangles', format: (v) => (v / 1000 | 0) + 'k' }); q.addBinding(stats, 'calls', { readonly: true, label: 'Draw calls', format: (v) => v | 0 });
  const def = { ...S }; p.addButton({ title: 'Reset' }).on('click', () => { Object.assign(S, def); p.refresh(); apply(); }); p.on('change', () => apply()); return p;
}
