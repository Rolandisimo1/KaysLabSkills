// All plots draw from tables embedded verbatim from source CSVs (see #data and #hashes).
const RAW = JSON.parse(document.getElementById('data').textContent);
function T(name){ const t = RAW[name]; if(!t) return []; return t.data.map(r => Object.fromEntries(t.columns.map((c,i)=>[c,r[i]]))); }
const SITE_COL = {Yard:'#E69F00', Woods:'#009E73', Both:'#0072B2'};
const BASE = {font:{family:'-apple-system,Segoe UI,Helvetica,Arial,sans-serif', size:13}, margin:{l:60,r:20,t:40,b:50}, hovermode:'closest', legend:{orientation:'h', y:-0.2}};
function lay(o){ return Object.assign({}, BASE, o); }
const CFG = {displaylogo:false, responsive:true, modeBarButtonsToRemove:['lasso2d','select2d']};
function uniq(a){ return [...new Set(a)]; }
function fillSelect(id, opts, def){ const s=document.getElementById(id); if(!s) return; s.innerHTML=opts.map(o=>`<option ${o===def?'selected':''}>${o}</option>`).join(''); }
const REG = [];   // functions to call on load
function reg(f){ REG.push(f); }

// ---------- Forest plots ----------
function forest(el, rows, opts){
  const d=document.getElementById(el); if(!d) return;
  const tr=opts.series.map(s=>{ const r=rows.filter(s.filter).filter(x=>x.estimate!==null);
    return {type:'scatter', mode:'markers', name:s.name, x:r.map(x=>x.estimate), y:r.map(x=>x.species), marker:{color:s.color, size:9, symbol:s.symbol||'circle'},
      error_x:{type:'data', symmetric:false, array:r.map(x=>x.ci_high-x.estimate), arrayminus:r.map(x=>x.estimate-x.ci_low), color:s.color, thickness:1.5, width:0},
      customdata:r.map(x=>[x.ci_low,x.ci_high,x.n_events]), hovertemplate:'%{y}: %{x:.2f} (%{customdata[0]:.2f} to %{customdata[1]:.2f}), %{customdata[2]} events<extra>'+s.name+'</extra>'}; });
  Plotly.newPlot(d, tr, lay({xaxis:Object.assign({title:opts.xtitle, zeroline:false}, opts.xaxis||{}), yaxis:{automargin:true, categoryorder:'array', categoryarray:opts.order},
     height:opts.height||480, margin:{l:160,r:20,t:40,b:60}, shapes:[{type:'line', yref:'paper', y0:0, y1:1, x0:opts.ref, x1:opts.ref, line:{dash:'dash', color:'#333', width:1}}],
     title:{text:opts.title, x:0}}), CFG);
}

// Register panel functions with reg(function(){ ... }); each reads tables with T('name').
window.addEventListener('load', ()=>REG.forEach(f=>{ try{ f(); }catch(e){ console.error(e); } }));
