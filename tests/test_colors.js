// Run by test_colors.py with Node or Deno. Receives the contents of colors.js.
const M = new Function(SOURCE + ';return MaterialYouColors')();
const palettes = {
    dark: {bg:'#0b0f10', surface:'#141b1d', high:'#192123', highest:'#1c2528', text:'#dde7eb', muted:'#a3adb1',
           outline:'#6d777b', link:'#46a8d6', visited:'#b489f3', accent:'#9fcede', onAccent:'#134653'},
    light: {bg:'#f7fafc', surface:'#e8eff2', high:'#dfe6ea', highest:'#d7e1e5', text:'#2b3437', muted:'#576164',
            outline:'#737c80', link:'#00668a', visited:'#7249ae', accent:'#216678', onAccent:'#f0fbff'}
};
const rgb = hex => ({r: parseInt(hex.slice(1,3),16), g: parseInt(hex.slice(3,5),16), b: parseInt(hex.slice(5,7),16), a: 1});
const result = {};
for (const mode of ['dark', 'light']) {
    const p = palettes[mode], colors = M.create(p, mode === 'dark');
    const out = result[mode] = {palette: p, link: colors.link, visited: colors.visited, map: {},
        visitedContrast: M.contrast(colors.visited, p.bg)};
    for (const hex of ['#ffffff','#f6f8fa','#eeeeee','#dddddd','#cccccc','#808080','#666666','#1f1f1f','#121212','#000000','#0d1117',
                       '#1a73e8','#0969da','#1f883d','#ff4500','#d93025','#fff3cd','#ffebe9','#dafbe1','#8250df','#1e293b']) {
        out.map[hex] = Object.fromEntries(['background','text','border'].map(t => [t, colors.map(t, rgb(hex))]));
        out.map[hex].onBg = M.contrast(out.map[hex].text, p.bg);
        out.map[hex].white = M.contrast(out.map[hex].background, out.map['#ffffff'].text);
    }
    out.alpha = colors.map('background', {r:255, g:255, b:255, a:.5});
}
const weak = {...palettes.light, accent: '#9fcede'};
result.weakLink = M.create(weak, false).link;
console.log(JSON.stringify(result));
