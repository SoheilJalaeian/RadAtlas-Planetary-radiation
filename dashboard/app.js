"use strict";

const $ = id => document.getElementById(id);
const db = JSON.parse($("payload").textContent);
const {models, epochs, mars, studies, pairs, config, sources} = db;
const uv = models.filter(r => r.radiation === "UV-B");
const cosmic = models.filter(r => r.radiation === "GCR");
const byId = Object.fromEntries(models.map(r => [r.scenario_id, r]));
const hosts = epochs.map(r => r.host);
const sun = byId[config.references["UV-B"]];
const column = r => Number(r.column_g_cm2).toLocaleString("en-US");
const fixed = (n, digits=2) => Number(n).toFixed(digits);
const shield = r => fixed(r.shielding_fraction * 100) + "%";
const relative = r => fixed(r.relative_exposure, r.host ? 4 : 2) + "×";
const star = host => `<i aria-hidden="true" class="star ${host}"></i>`;
const caseName = r => r.host ? `${r.host} · ${r.epoch}` : `${column(r)} g/cm²`;
const paths = {
  compare:"M3 7h18l-4-4M21 17H3l4 4",
  grid:"M3 3h7v7H3z M14 3h7v7h-7z M3 14h7v7H3z M14 14h7v7h-7z",
  table:"M3 4h18v16H3z M3 9h18M3 14.5h18M10 9v11",
  flask:"M9 3h6M10 3v7L4 19q-1 2 2 2h12q3 0 2-2l-6-9V3M8 14h8",
  book:"M12 6Q7 3 2 5v15q5-2 10 1 5-3 10-1V5q-5-2-10 1v15",
  download:"M12 3v12m-5-5 5 5 5-5M4 15v5h16v-5",
  info:"M22 12a10 10 0 1 1-20 0 10 10 0 0 1 20 0M12 11v5M12 7.5V8",
  reset:"M3 4v6h6M3 10a9 9 0 1 1 1 7",
  right:"m9 6 6 6-6 6",
  close:"M6 6l12 12M18 6 6 18",
  calculator:"M6 2h12q2 0 2 2v16q0 2-2 2H6q-2 0-2-2V4q0-2 2-2M8 6h8v3H8zM8 13h.1M12 13h.1M16 13h.1M8 17h.1M12 17h.1M16 17h.1",
  shield:"M12 2q4 3 9 3v6q0 7-9 11-9-4-9-11V5q5 0 9-3zM8 12l3 3 5-6",
  spark:"M10 4Q9 13 2 13q7 1 8 9 1-8 8-9-7 0-8-9zM19 2v6m-3-3h6",
  sun:"M17 12a5 5 0 1 1-10 0 5 5 0 1 1 10 0M12 1v2.5M12 20.5V23M1 12h2.5M20.5 12H23M4 4l2 2m12 12 2 2M4 20l2-2M18 6l2-2",
  layers:"m12 2 10 5-10 5L2 7zM2 12l10 5 10-5M2 17l10 5 10-5",
  external:"M14 3h7v7M21 3 11 13M10 5H4v15h15v-6",
};
const icon = name => `<svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round" stroke-linecap="round" aria-hidden="true"><path d="${paths[name]}"/></svg>`;
document.querySelectorAll("[data-icon]").forEach(el => el.outerHTML = icon(el.dataset.icon));
$("stats").innerHTML = [
  ["layers",models.length,"Model scenarios"],["sun",hosts.length,"Host stars"],
  ["flask",pairs.length,"Evidence pairs"],["book",sources.length,"Sources"]
].map(([glyph,n,label]) => `<div class="stat"><b>${icon(glyph)}${n}</b><span>${label}</span></div>`).join("");
$("host").innerHTML = hosts.map(h => `<option>${h}</option>`).join("");

const metrics = {
  surface: {unit:"W/m²", value:r=>+r.surface, format:r=>r.surface, step:3},
  incoming: {unit:"W/m²", value:r=>+r.incoming, format:r=>r.incoming, step:6},
  shielding: {unit:"%", value:r=>100*r.shielding_fraction, format:r=>fixed(100*r.shielding_fraction,1), step:25},
  relative: {unit:"× Sun", value:r=>+r.relative_exposure, format:r=>fixed(r.relative_exposure,3), step:3.5}
};
function plot() {
  const {unit,value,format,step} = metrics[$("metric").value];
  const log = $("log").checked;
  const min = Math.floor(Math.log10(Math.min(...uv.map(value)))) - 1;
  const max = Math.max(...uv.map(value));
  const ticks = log ? Array.from({length:Math.floor(Math.log10(max*1.05))-min+1},(_,i)=>10**(min+i))
                    : [0,1,2,3,4].map(n=>n*step);
  const height = v => 90 * (log ? (Math.log10(v)-min)/(Math.log10(max)-min) : v/(4*step));
  $("plot").innerHTML = `<span class="axis-title">${unit}</span><div class="axis">
    ${ticks.map(t=>`<div class="tick" style="bottom:${height(t)}%"><span>${+t.toPrecision(4)}</span></div>`).join("")}</div>` +
    hosts.map(h=>`<div class="group">${uv.filter(r=>r.host===h).map(r=>{
      const label = `${caseName(r)} · ${format(r)} ${unit}`;
      return `<button class="bar ${r.epoch === "Modern" ? "modern" : ""}" data-case="${r.scenario_id}"
        title="${label}" aria-label="Inspect ${label}"><span class="fill" style="height:${height(value(r))}%"><b>${format(r)}</b></span></button>`;
    }).join("")}<span class="key">${star(h)}${h}</span></div>`).join("");
  inspect();
}

function selected() {
  return uv.find(r => r.host === $("host").value && r.epoch === $("epoch").value);
}
function inspect() {
  const r = selected();
  $("sun-icon").innerHTML = star(r.host);
  document.querySelectorAll(".bar").forEach(b=>b.setAttribute("aria-pressed",b.dataset.case===r.scenario_id));
  $("readout").innerHTML = `<div class="dial">
    <svg viewBox="0 0 180 180" aria-hidden="true">
      <defs><linearGradient id="arc" x1=".1" y1="0" x2=".9" y2="1">
        <stop stop-color="#5ce5dc"/><stop offset=".52" stop-color="#859bff"/><stop offset="1" stop-color="#bf83ff"/>
      </linearGradient></defs>
      <g transform="rotate(-90 90 90)" fill="none">
        <circle cx="90" cy="90" r="77" stroke="#2a2c41" stroke-width="13"/>
        <circle cx="90" cy="90" r="77" stroke="url(#arc)" stroke-width="13" pathLength="100" stroke-dasharray="${100*r.shielding_fraction} 100"/>
        <circle cx="90" cy="90" r="64" stroke="#565875" stroke-width="3" pathLength="120" stroke-dasharray=".35 1.65"/>
      </g>
    </svg><div class="dial-text">${icon("shield")}<b>${shield(r)}</b><span>Shielding</span></div></div>
    <div class="readings">
      <div><span>Incoming UV-B</span><b>${r.incoming} <small>${r.unit}</small></b></div>
      <div><span>Surface UV-B</span><b>${r.surface} <small>${r.unit}</small></b></div>
      <div><span>vs. modern Sun</span><b class="purple">${relative(r)}</b></div>
    </div>`;
  const epoch = epochs.find(e=>e.host===r.host);
  $("takeaway").innerHTML = r.scenario_id === "f0v-modern" ?
    `Compared with the modern Sun, modern F0V receives <strong>${fixed(r.incoming/sun.incoming)}×</strong> as much UV-B above the atmosphere but only <strong>${fixed(100*r.relative_exposure,1)}%</strong> as much at the surface.` :
    `For ${r.host}, shielding rises by <strong>${fixed(epoch.shielding_change_percentage_points)} percentage points</strong> from 3.9 Ga to modern. Surface UV-B falls by <strong>${fixed((1-epoch.surface_modern_over_early)*100,1)}%</strong>.`;
}
function depthChart() {
  const key = $("dose").value;
  const base = byId[config.references.GCR];
  const maximum = Math.max(...cosmic.map(r=>+r[key]));
  $("gcr").innerHTML = `<p class="sub">Atmospheric column · ${key==="surface"?"mSv/year":"multiple of full-column dose"} · ${base.moment_pct_earth}% Earth magnetic moment</p>` +
    cosmic.map(r=>`<button class="depth" data-model="${r.scenario_id}"><span>${column(r)} g/cm²</span>
      <i><em style="width:${100*r[key]/maximum}%"></em></i><b>${key==="surface"?r.surface:relative(r)}</b></button>`).join("") +
    `<div class="details">Full column &nbsp; ${base.surface} ${base.unit}${cite(base.source_id)}</div>`;
}
function cite(id) {
  const source = sources.find(s=>s.source_id===id);
  const label = {ATRI:"Atri et al. · Table XV",RUG:"Rugheimer et al. · Table A2",RAD:"NASA · Curiosity RAD",JOUX:"Joux et al. · Fig. 1",MASE:"Beblo-Vranesevic et al. · Fig. 1 G–L"};
  return `<a class="link" target="_blank" rel="noopener noreferrer" href="${source.url}">${label[id] || source.citation}${icon("external")}</a>`;
}
$("rad").innerHTML = `<div class="rad-sub">Curiosity RAD · ${mars.epoch}</div>
  <strong>≈ ${mars.surface} <small>${mars.unit}</small></strong>
  <p>Galactic cosmic-ray contribution to absorbed dose. Excluded from model ratios.</p>
  <div class="details"><button class="link" data-action="mars">Unit conversion ${icon("right")}</button>${cite(mars.source_id)}</div>`;

// A decorative shaded sphere. The texture carries no observational data.
function drawMars() {
  const canvas = $("planet"), ctx = canvas.getContext("2d");
  const n = canvas.width, bitmap = ctx.createImageData(n,n);
  const noise = (x,y) => {
    const v = Math.sin(13.23*x+43.75*y)*7865;
    return v-Math.floor(v);
  };
  function field(x,y) {
    const a=Math.floor(x), b=Math.floor(y), u=x-a, v=y-b;
    return (1-v)*((1-u)*noise(a,b)+u*noise(a+1,b))+v*((1-u)*noise(a,b+1)+u*noise(a+1,b+1));
  }
  for(let i=0;i<n*n;i++) {
    const x=(i%n-n/2)/(n*.49), y=(Math.floor(i/n)-n/2)/(n*.49);
    if(x*x+y*y>1) continue;
    const z=Math.sqrt(1-x*x-y*y);
    const light=Math.max(0,-.86*x+.45*y+.18*z);
    let grain=0;
    for(let f=4;f<=256;f*=2) grain+=(field(f*(x+z/3),f*y*1.5)-.5)/Math.sqrt(f);
    const shade=Math.max(.03,light**.7*(.92+grain)+.26*(1-z)**4);
    bitmap.data.set([245*shade+11,121*shade+10,77*shade+16,255],4*i);
  }
  ctx.putImageData(bitmap,0,0);
}

const modal = document.querySelector("dialog");
function show(title,content) {
  $("dialog-heading").textContent = title;
  $("body").innerHTML = content;
  modal.showModal();
  modal.scrollTop=0;
}
const equation = (label,formula) => `<div class="eq"><span>${label}</span><b>${formula}</b></div>`;
function calculation(r) {
  const ref = byId[r.reference_id];
  if (r.host) {
    show(caseName(r),`<p>${r.atmosphere} · UV-B ${r.band} · ${r.unit}</p>
      ${equation("Atmospheric shielding · blocked fraction × 100",`(1 − ${r.surface} ÷ ${r.incoming}) × 100 ≈ ${shield(r)}`)}
      ${equation("Surface irradiance ÷ modern Sun surface irradiance",`${r.surface} ÷ ${ref.surface} ≈ ${relative(r)}`)}
      ${equation("Incoming irradiance ÷ modern Sun incoming irradiance",`${r.incoming} ÷ ${ref.incoming} ≈ ${fixed(r.incoming/ref.incoming,4)}×`)}
      <p>The published surface value already accounts for atmospheric attenuation. The reference is always the modern Sun case.</p>
      <div class="details">${cite(r.source_id)}<button class="link" data-epoch="${r.host}">Compare epochs ${icon("right")}</button></div>`);
  } else {
    show(`Cosmic rays · ${caseName(r)}`,`<p>${r.atmosphere} · ${r.moment_pct_earth}% Earth magnetic moment</p>
      ${equation("Modeled annual dose",r.surface+" "+r.unit)}
      ${equation(`Annual dose ÷ annual dose at ${column(ref)} g/cm²`,`${r.surface} ÷ ${ref.surface} ≈ ${relative(r)}`)}
      <p>The preprint uses a weighted dose. Its atmospheric columns have no assigned UV-B host stars. The Mars observation uses a separate dose convention.</p>${cite(r.source_id)}`);
  }
}
function epochComparison(host) {
  const e = epochs.find(r=>r.host===host);
  const now = byId[host.toLowerCase()+"-modern"], early = byId[host.toLowerCase()+"-early"];
  show(host+" · atmospheric change",`<p>Modern compared with 3.9 billion years ago</p>
    ${equation("Incoming UV-B · modern ÷ early",`${now.incoming} ÷ ${early.incoming} ≈ ${fixed(e.incoming_modern_over_early,3)}×`)}
    ${equation("Surface UV-B · modern ÷ early",`${now.surface} ÷ ${early.surface} ≈ ${fixed(e.surface_modern_over_early,3)}×`)}
    ${equation("Shielding · modern minus early, in percentage points",`${shield(now)} − ${shield(early)} ≈ +${fixed(e.shielding_change_percentage_points)} pp`)}
    <p>Differences use unrounded values. Several atmospheric properties change between epochs, so this comparison cannot isolate an ozone effect.</p>${cite(e.source_id)}`);
}
function marsDetails() {
  show("Mars · absorbed dose rate",`<p>${mars.epoch} · Curiosity RAD</p>
    ${equation("Approximate absorbed dose rate · divide by 1,000",`${mars.surface} ${mars.unit} = ${fixed(mars.converted_value,3)} ${mars.converted_unit}`)}
    <p>Only the metric prefix changes. Absorbed dose in gray and the modeled dose equivalent in sievert cannot be compared by changing time units.</p>${cite(mars.source_id)}`);
}

function table(headers, rows) {
  return `<div class="scroll"><table><thead><tr>${headers.map(h=>`<th scope="col">${h}</th>`).join("")}</tr></thead>
    <tbody>${rows.map(([action,first,...cells])=>`<tr ${action}><td><button class="link" ${action}>${first}</button></td>
      ${cells.map(c=>`<td>${c}</td>`).join("")}<td>${icon("right")}</td></tr>`).join("")}</tbody></table></div>`;
}
const datasets = [
  {label:"UV-B",file:"scenarios.csv", source:"RUG",
   note:`Earth analogs · ${sun.band} · modern Sun reference of ${sun.surface} ${sun.unit}`,
   head:["Host star","Epoch","Incoming (W/m²)","Surface (W/m²)","Shielding","vs. modern Sun",""],
   rows:uv.map(r=>[`data-model="${r.scenario_id}"`, star(r.host)+r.host,r.epoch,r.incoming,r.surface,shield(r),relative(r)])},
  {label:"Epoch changes",file:"epochs.csv", source:"RUG",
   note:"Ratios divide modern by early (3.9 Ga). Shielding changes are in percentage points.",
   head:["Host star","Incoming ratio","Surface ratio","Shielding change",""],
   rows:epochs.map(e=>[`data-epoch="${e.host}"`, star(e.host)+e.host,fixed(e.incoming_modern_over_early,3)+"×",fixed(e.surface_modern_over_early,3)+"×","+"+fixed(e.shielding_change_percentage_points)+" pp"])},
  {label:"Cosmic rays",file:"scenarios.csv", source:"ATRI",
   note:"Earth atmospheric composition at a fixed magnetic moment. Ratios use the full column.",
   head:["Column (g/cm²)","Earth magnetic moment","Dose (mSv/year)","vs. full column",""],
   rows:cosmic.map(r=>[`data-model="${r.scenario_id}"`,column(r),r.moment_pct_earth+"%",r.surface,relative(r)])},
  {label:"Mars",file:"mars.csv", source:"RAD",
   note:"Approximate measured rate. Excluded from both model grids.",
   head:["Instrument","Time window","Absorbed dose rate","Converted rate",""],
   rows:[['data-action="mars"',"Curiosity RAD",mars.epoch,"≈ "+mars.surface+" "+mars.unit,"≈ "+fixed(mars.converted_value,3)+" "+mars.converted_unit]]}
];
let active = 0;
function dataView(index) {
  active = index;
  const data = datasets[index];
  $("compare").hidden = data.source === "RAD";
  $("datasets").innerHTML = datasets.map((d,i)=>`<button aria-pressed="${i===index}" data-tab="${i}">${d.label}</button>`).join("");
  $("datatable").innerHTML = table(data.head,data.rows) + `<div class="details"><span>${data.note}</span>${cite(data.source)}</div>`;
}
const requirements = config.pilot_requirements_from_roadmap;
$("params").innerHTML = `<h2>Audit parameters</h2>
  <div class="parameters">${[
    ["UV-B reference",config.references["UV-B"]],["Cosmic-ray reference",config.references.GCR],
    ["Synthetic data",config.synthetic_data?"Yes":"None"],["Pilot minimum",requirements.min_strains+" strains"],
    ["Minimum per class",requirements.min_per_class+" strains"],["Genera per class","At least "+requirements.min_genera_per_class],
    ["Genus-disjoint folds",requirements.genus_disjoint_folds],["Published binary classes",requirements.require_published_binary_classes?"Required":"Optional"]
  ].map(([k,v])=>equation(k,v)).join("")}</div>
  <p>The pilot thresholds are planning choices. Neither study supports the planned binary comparison. No genome pairs were verified, so no model was fitted or scored.</p>`;

function progress(s) {
  return `<div><div class="row"><b>${s.endpoint_id}</b>${s.measured_strains} / ${s.planning_minimum}</div>
    <div class="track ${s.endpoint_id==="Ionizing"?"ion":""}"><span style="width:${100*s.measured_strains/s.planning_minimum}%"></span></div>
    <div class="sub">${s.count_shortfall} isolates below pilot minimum</div></div>`;
}
const supported = pairs.filter(r=>r.comparable_strains>0).length;
$("summary").innerHTML = `<div><h3>${supported} of ${pairs.length} pairs comparable</h3><p>Both endpoints are descriptive only.</p></div>` + studies.map(progress).join("");
$("studies").innerHTML = studies.map(s=>`<article>
  <div class="row"><h2>${s.endpoint_id} study</h2><span class="tag">${s.status}</span></div>
  <p>${s.subset} · ${s.quantity} (${s.unit})</p>${progress(s)}
  <p>${s.reported_groups}. ${s.verified_genome_pairs} verified genome pairs.</p>${cite(s.source_id)}</article>`).join("");
function evidenceView() {
  const rows = pairs.flatMap((p,i)=>{
    const r = byId[p.scenario_id];
    if (($("family").value && r.radiation!==$("family").value) ||
        ($("endpoint").value && p.endpoint_id!==$("endpoint").value)) return [];
    return [[`data-pair="${i}"`,caseName(r),p.endpoint_id,`${p.comparable_strains} / ${p.measured_strains}`,p.primary_reason]];
  });
  $("count").textContent = rows.length+" pairs";
  $("matrix").innerHTML = table(["Model scenario","Lab endpoint","Comparable / measured","Primary obstacle",""],rows);
}
function pairView(p) {
  const r = byId[p.scenario_id], s = studies.find(v=>v.source_id===p.study_source);
  show(caseName(r)+" · "+p.endpoint_id+" study",`<p>${p.status} · ${p.data_mode}</p>
    ${equation("Coverage · comparable ÷ measured",`${p.comparable_strains} ÷ ${p.measured_strains} = ${p.coverage==="N/A"?"N/A":p.coverage*100+"%"}`)}
    <p><b>Model</b> · ${r.radiation} ${r.band} · ${r.surface} ${r.unit}</p>
    <p><b>Study</b> · ${s.spectrum} · ${s.quantity} (${s.unit}) · ${s.time_basis} · ${s.sample_state}</p>
    <h3>Failed checks</h3><ol>${p.failed_checks.split(" | ").map(reason=>`<li>${reason}</li>`).join("")}</ol>
    <p>${p.permitted_conclusion}.</p><div class="details">${cite(p.model_source)}${cite(p.study_source)}</div>`);
}
const exclusions = $("exclusions");
const heading = document.createElement("h2");
heading.textContent = "Exclusion log";
exclusions.replaceChildren(heading);
for (const entry of db.exclusions) {
  const row = document.createElement("div");
  row.className = "entry";
  const label = document.createElement("b");
  label.textContent = entry.source_id + " · " + entry.scope;
  const reason = document.createElement("p");
  reason.textContent = entry.reason;
  row.append(label, reason);
  exclusions.append(row);
}
$("sources").innerHTML = sources.map(s=>`<article><div class="row">
  <h3><span class="tag">${s.source_id}</span> ${s.citation}</h3>
  <a class="link" target="_blank" rel="noopener noreferrer" href="${s.url}" aria-label="Open ${s.citation}">Open ${icon("external")}</a></div>
  <p>${s.location} · Accessed ${s.accessed}</p><p>${s.reuse}</p></article>`).join("");
$("hashes").innerHTML = Object.entries(db.inputs).map(([file,hash])=>`<div class="entry"><b>${file}</b> <code>${hash}</code></div>`).join("");


function download(name,content) {
  const a = document.createElement("a");
  const type = name.endsWith(".csv") ? "text/csv" : "application/json";
  a.href=URL.createObjectURL(new Blob([content],{type:type+";charset=utf-8"}));
  a.download=name;
  a.click();
  setTimeout(()=>URL.revokeObjectURL(a.href),30000);
}
function exportMenu() {
  const files = {"scenarios.csv":"All 11 model scenarios","epochs.csv":"Epoch changes","mars.csv":"Mars observation",
    "endpoints.csv":"Study summaries","evidence.csv":"All 22 evidence pairs","sources.csv":"Source register",
    "exclusions.csv":"Exclusion log","config.json":"Audit parameters","audit.json":"All data and parameters"};
  show("Export data",`<p>Download the reviewed tables at their original precision. The JSON bundle includes input checksums.</p>
    ${Object.entries(files).map(([file,label])=>`<button class="file" data-file="${file}">${icon("download")}${label}<span>${file}</span></button>`).join("")}`);
}
function tableExport() {
  const {file,source} = datasets[active];
  if (file!=="scenarios.csv") return download(file,db.csv[file]);
  const lines = db.csv[file].trimEnd().split("\n");
  download(source==="RUG"?"uv-b.csv":"cosmic-rays.csv",
    lines.filter((line,i)=>!i || models[i-1].source_id===source).join("\n")+"\n");
}
const actions = {
  reset:()=>{
    $("host").selectedIndex=0;
    $("epoch").selectedIndex=0;
    $("metric").selectedIndex=0;
    $("log").checked=true;
    plot();
  },
  calculate:()=>calculation(selected()),
  compare:compareCases,mars:marsDetails,export:exportMenu,close:()=>modal.close(),"table-csv":tableExport,
  "uv-info":()=>show("UV-B by host star",`<p>The eight Earth analogs model UV-B in the ${sun.band} band. Early (3.9 Ga) means 3.9 billion years ago. Select any bar to inspect its scenario.</p>
    <p>Incoming irradiance is measured at the top of the modeled atmosphere. Shielding is the percentage removed before reaching the surface. Relative exposure divides surface irradiance by ${sun.surface} ${sun.unit}.</p>
    <p>On the log scale each equal vertical interval represents a tenfold increase. Read the values above the bars or switch to linear scale for lengths proportional to the values.</p>${cite(sun.source_id)}`),
  "gcr-info":()=>show("Galactic cosmic rays",`<p>Each bar represents one published column depth at Earth’s magnetic moment. Select a bar to see its reference calculation. These three scenarios are independent of the UV-B grid.</p>${cite("ATRI")}`)
};
document.addEventListener("click",event=>{
  const target = event.target.closest("button,tr");
  if (!target) return;
  const d=target.dataset;
  if (d.action) actions[d.action]();
  if (d.case) {
    $("host").value=byId[d.case].host;
    $("epoch").value=byId[d.case].epoch;
    inspect();
  }
  if (d.tab!==undefined) {
    dataView(+d.tab);
    $("datasets").children[active].focus({preventScroll:true});
  }
  if (d.file) {
    const {csv,...bundle}=db;
    download(d.file,csv[d.file] ?? JSON.stringify(d.file==="config.json"?config:bundle,null,2)+"\n");
  }
  if (d.model) calculation(byId[d.model]);
  if (d.epoch) epochComparison(d.epoch);
  if (d.pair!==undefined) pairView(pairs[d.pair]);
});
modal.addEventListener("click",e=>{
  if(e.target===modal && !modal.matches(":hover")) modal.close();
});
function navigate() {
  let page=location.hash.slice(1);
  if (!["overview","data","evidence","references"].includes(page)) page="overview";
  document.querySelectorAll("main section").forEach(el=>el.hidden=el.id!==page);
  document.querySelectorAll("nav a").forEach(el=>{
    if(el.hash==="#"+page) el.setAttribute("aria-current","page");
    else el.removeAttribute("aria-current");
  });
  window.scrollTo(0,0);
}
window.addEventListener("hashchange",navigate);
$("host").onchange=$("epoch").onchange=inspect;
$("log").onchange=plot;
$("metric").onchange=()=>{
  if ($("metric").value==="shielding") $("log").checked=false;
  plot();
};
$("dose").onchange=depthChart;
$("family").onchange=$("endpoint").onchange=evidenceView;
plot();
depthChart();
drawMars();
dataView(0);
evidenceView();
navigate();


function compareCases() {
  const rows = datasets[active].source==="ATRI" ? cosmic : uv;
  const ref = byId[rows[0].reference_id];
  const options = rows.map(r=>`<option value="${r.scenario_id}">${caseName(r)}</option>`).join("");
  show("Compare cases",`<p>${ref.host?"UV-B · "+ref.band:"Galactic cosmic rays · Earth magnetic moment"}</p>
    <div class="fields">
      <label><b class="purple">Case A</b><select id="caseA">${options}</select></label>
      <label><b class="cyan">Case B</b><select id="caseB">${options}</select></label>
    </div>
    <div id="comparison" aria-live="polite"></div>
    <p>Each pair of bars uses its own linear scale. These comparisons leave the audit reference unchanged.</p>${cite(ref.source_id)}`);
  $("caseA").value = ref.host && selected()!==ref ? selected().scenario_id : rows[0].scenario_id;
  $("caseB").value = ref.scenario_id;
  $("caseA").onchange=$("caseB").onchange=compareValues;
  compareValues();
}
function compareValues() {
  const a=byId[$("caseA").value], b=byId[$("caseB").value];
  function comparison(label,key) {
    const x=+a[key], y=+b[key], isShield=key==="shielding_fraction";
    const scale=isShield ? 1 : Math.max(x,y);
    const ratio = x/y;
    const text = isShield ? `A − B = ${fixed(100*(x-y))} pp`
                          : `A ÷ B ≈ ${fixed(ratio,ratio<.01?5:3)}×`;
    return `<div class="comparison">
      <div class="row"><b>${label}</b><span>${text}</span></div>
      ${[a,b].map((r,i)=>`<div class="compare-row"><span>${i?"B":"A"}</span>
        <div class="track ${i?"ion":""}"><span style="width:${100*r[key]/scale}%"></span></div>
        <span>${isShield?shield(r):r[key]+" "+r.unit}</span></div>`).join("")}</div>`;
  }
  $("comparison").innerHTML = a.host ?
    comparison("Incoming UV-B","incoming")+comparison("Surface UV-B","surface")+comparison("Shielding","shielding_fraction")+
    '<div class="sub">Shielding differences use percentage points (pp).</div>' :
    comparison("Annual dose","surface");
}
