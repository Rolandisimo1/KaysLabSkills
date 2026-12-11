// Headless functional test of the dashboard: load the page with a recording stub in place of Plotly,
// run every registered plot function, change every <select> to every option, and report
// script errors, missing plot targets and plots with empty data.
const fs = require('fs'); const { JSDOM, VirtualConsole } = require('jsdom');
let html = fs.readFileSync(process.argv[2], 'utf8');
const i0 = html.indexOf('<script id="plotlyjs">'); const i1 = html.indexOf('</script>', i0) + 9;
if (i0 < 0) throw new Error('plotly block not found');
html = html.slice(0, i0) + '<script>window.__calls=[];window.Plotly={newPlot:function(el,tr,lay){const id=typeof el==="string"?el:el.id;window.__calls.push({id:id,n:tr.length,lens:tr.map(t=>(t.x||t.y||t.z||[]).length),title:(lay&&lay.title&&lay.title.text)||""});if(typeof el==="string"&&!document.getElementById(el))throw new Error("missing plot target "+el);}};</script>' + html.slice(i1);
const errors = []; const vc = new VirtualConsole(); vc.on('jsdomError', e => errors.push(String(e.message || e))); vc.on('error', e => errors.push(String(e)));
const dom = new JSDOM(html, { runScripts: 'dangerously', virtualConsole: vc });
const w = dom.window;
w.addEventListener('error', e => errors.push(String(e.message)));
w.dispatchEvent(new w.Event('load'));
const selects = [...w.document.querySelectorAll('select')];
for (const s of selects) { for (const o of [...s.options]) { s.value = o.value; s.dispatchEvent(new w.Event('change')); } }
const calls = w.__calls;
const empty = calls.filter(c => c.n === 0 || c.lens.every(l => l === 0));
const ids = [...new Set(calls.map(c => c.id))];
const divs = [...w.document.querySelectorAll('div.plot')].map(d => d.id);
const neverDrawn = divs.filter(d => !ids.includes(d));
console.log(JSON.stringify({ plot_calls: calls.length, distinct_plots: ids.length, plot_divs: divs.length, selects: selects.map(s => s.id + ':' + s.options.length),
  errors: errors.slice(0, 10), empty_plots: empty.slice(0, 10).map(c => c.id + ' ' + c.title), never_drawn: neverDrawn }, null, 1));
process.exit(errors.length || neverDrawn.length ? 1 : 0);
