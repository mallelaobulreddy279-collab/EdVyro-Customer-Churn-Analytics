from pathlib import Path
import json, pandas as pd
ROOT = Path(__file__).resolve().parent.parent
sc = pd.read_csv(ROOT / "data/clean/customer_churn_scored.csv")
cols = ["customer_id", "tenure_months", "tenure_band", "subscription_type", "monthly_charges", "contract_type", "support_tickets", "payment_method", "churn_flag", "risk_score", "risk_band", "segment"]
data = json.dumps(sc[cols].to_dict("records"))
HTML = r"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Customer Churn KPI Dashboard</title>
<style>
:root{--bg:#f5f7fa;--card:#fff;--ink:#1b2430;--mute:#5b6675;--line:#dde3ea;--ret:#0072B2;--chu:#D55E00;--acc:#1F3A5F}
@media (prefers-color-scheme:dark){:root{--bg:#10151c;--card:#19212b;--ink:#e8edf3;--mute:#9aa7b6;--line:#2c3744;--ret:#56B4E9;--chu:#E69F00;--acc:#9cc3ec}}
*{box-sizing:border-box}body{margin:0;font:15px/1.45 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;background:var(--bg);color:var(--ink)}
header{background:var(--acc);color:#fff;padding:20px 24px}header h1{margin:0 0 4px;font-size:22px}header p{margin:0;opacity:.9;font-size:14px}
@media (prefers-color-scheme:dark){header{color:#0b1118}}
main{max-width:1180px;margin:0 auto;padding:18px}
.filters{display:flex;flex-wrap:wrap;gap:14px;align-items:flex-end;background:var(--card);border:1px solid var(--line);border-radius:10px;padding:14px 16px;margin-bottom:16px}
.filters label{display:flex;flex-direction:column;font-size:12px;color:var(--mute);gap:4px;font-weight:600}
select,button{font:inherit;padding:7px 10px;border-radius:7px;border:1px solid var(--line);background:var(--card);color:var(--ink);min-width:160px}
button{cursor:pointer;min-width:0;font-weight:600}button:hover{border-color:var(--acc)}
:focus-visible{outline:3px solid var(--chu);outline-offset:2px}
.kpis{display:grid;grid-template-columns:repeat(auto-fit,minmax(165px,1fr));gap:12px;margin-bottom:16px}
.kpi{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:12px 14px}.kpi span{display:block;font-size:12px;color:var(--mute);font-weight:600}
.kpi b{display:block;font-size:26px;margin-top:2px}.kpi small{color:var(--mute);font-size:12px}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(340px,1fr));gap:14px;margin-bottom:16px}
.card{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:14px 16px}.card h2{font-size:15px;margin:0 0 2px}.card p.sub{margin:0 0 10px;color:var(--mute);font-size:12px}
.row{display:grid;grid-template-columns:150px 1fr 96px;gap:8px;align-items:center;margin:7px 0;font-size:13px}
.bar{display:flex;height:20px;border-radius:5px;overflow:hidden;background:var(--line)}
.bar i{display:block;height:100%}.bar .r{background:var(--ret)}.bar .c{background:var(--chu)}
.lab{overflow:hidden;text-overflow:ellipsis;white-space:nowrap}.val{text-align:right;color:var(--mute);font-variant-numeric:tabular-nums}
.legend{display:flex;gap:16px;font-size:12px;color:var(--mute);margin:4px 0 0}.legend i{display:inline-block;width:11px;height:11px;border-radius:3px;margin-right:5px;vertical-align:-1px}
.insight{background:var(--card);border-left:5px solid var(--chu);border-radius:8px;padding:12px 16px;margin-bottom:16px}
table{width:100%;border-collapse:collapse;font-size:13px}th,td{padding:6px 8px;border-bottom:1px solid var(--line);text-align:left}th{color:var(--mute);font-size:12px}
.tag{padding:2px 8px;border-radius:12px;font-size:12px;font-weight:700}.High{background:var(--chu);color:#fff}.Medium{background:#E69F00;color:#000}.Low{background:var(--ret);color:#fff}
@media (prefers-color-scheme:dark){.High,.Low{color:#0b1118}}
.note{color:var(--mute);font-size:12px;margin:10px 0 24px}.scroll{overflow-x:auto}
.empty{color:var(--mute);padding:20px;text-align:center}
</style></head><body>
<header><h1>Customer Churn KPI Dashboard</h1><p>Churn · retention · revenue at risk · customer segments — synthetic subscription data (15 customers, currency assumed INR)</p></header>
<main>
<section class="filters" aria-label="Filters">
<label>Contract type<select id="f-contract"></select></label>
<label>Tenure band<select id="f-tenure"></select></label>
<label>Payment method<select id="f-pay"></select></label>
<button id="reset" type="button">Reset filters</button>
<span id="count" role="status" aria-live="polite" style="color:var(--mute);font-size:13px"></span>
</section>
<section class="kpis" id="kpis" aria-label="Key performance indicators"></section>
<div class="insight" id="insight" role="status" aria-live="polite"></div>
<section class="grid">
<div class="card"><h2>Churn by contract type</h2><p class="sub">Customers retained vs churned (bar = all customers in group)</p><div id="ch-contract"></div></div>
<div class="card"><h2>Churn by tenure band</h2><p class="sub">Newer customers vs established customers</p><div id="ch-tenure"></div></div>
<div class="card"><h2>Churn by payment method</h2><p class="sub">Interpret with care — overlaps with contract type</p><div id="ch-pay"></div></div>
<div class="card"><h2>Monthly revenue: kept vs lost</h2><p class="sub">MRR (₹) by contract type</p><div id="ch-rev"></div></div>
<div class="card"><h2>Support tickets vs churn</h2><p class="sub">Customers by ticket count</p><div id="ch-tix"></div></div>
<div class="card"><h2>Behaviour segments</h2><p class="sub">Task 4 rule-based segments</p><div id="ch-seg"></div></div>
</section>
<div class="legend" aria-hidden="true"><span><i style="background:var(--ret)"></i>Retained</span><span><i style="background:var(--chu)"></i>Churned</span></div>
<section class="card" style="margin-top:14px"><h2>Customer list with risk score</h2><p class="sub">Sorted by risk score (rules in 04_Segmentation_and_Risk_Model/risk_score_rules.md)</p><div class="scroll"><table id="tbl"></table></div></section>
<p class="note"><b>Definitions:</b> churn rate = churned ÷ customers · retention = 1 − churn · MRR = Σ monthly charges · revenue at risk = MRR of churned customers (monthly run-rate already lost) · exposed MRR = MRR of retained customers with risk score ≥ 35. <b>Caution:</b> only 15 customers — groups of 1–6 people; rates describe this sample and do not show cause.</p>
</main>
<script>
const DATA = __DATA__;
const TEN = ["0-6 months","7-12 months","13-24 months","25+ months"];
const uniq = (k, order) => order || [...new Set(DATA.map(d => d[k]))].sort();
const sel = {contract:"f-contract", tenure:"f-tenure", pay:"f-pay"};
const keys = {contract:"contract_type", tenure:"tenure_band", pay:"payment_method"};
const opts = {contract:uniq("contract_type",["Month-to-Month","One Year","Two Year"]), tenure:uniq("tenure_band",TEN), pay:uniq("payment_method")};
for (const k in sel){const s=document.getElementById(sel[k]); s.innerHTML='<option value="">All</option>'+opts[k].map(o=>`<option>${o}</option>`).join(''); s.addEventListener('change',render);}
document.getElementById('reset').onclick=()=>{for(const k in sel)document.getElementById(sel[k]).value='';render();};
const money = v => "₹"+v.toLocaleString("en-IN",{minimumFractionDigits:2,maximumFractionDigits:2});
const pct = v => (100*v).toFixed(1)+"%";
function filtered(){return DATA.filter(d=>{for(const k in sel){const v=document.getElementById(sel[k]).value; if(v&&d[keys[k]]!==v)return false;}return true;});}
function stackBars(id, rows){ // rows: [{label, ret, chu, extra}]
  const el=document.getElementById(id); if(!rows.length){el.innerHTML='<div class="empty">No customers match the filters</div>';return;}
  const max=Math.max(...rows.map(r=>r.ret+r.chu));
  el.innerHTML=rows.map(r=>{const t=r.ret+r.chu; const w=t/max*100; const cr=t?r.chu/t:0;
    return `<div class="row" role="img" aria-label="${r.label}: ${r.chu} churned, ${r.ret} retained${r.suffix||''}"><span class="lab" title="${r.label}">${r.label}</span>
    <div class="bar" style="width:${w}%"><i class="r" style="width:${t?r.ret/t*100:0}%"></i><i class="c" style="width:${t?r.chu/t*100:0}%"></i></div>
    <span class="val">${r.text||`${pct(cr)} · ${r.chu}/${t}`}</span></div>`}).join('');
}
function groupRows(data,key,order,fmt){return order.filter(o=>data.some(d=>d[key]===o)).map(o=>{const g=data.filter(d=>d[key]===o);const chu=g.filter(d=>d.churn_flag).length;return{label:o,chu,ret:g.length-chu,text:fmt?fmt(g,chu):undefined};});}
function render(){
  const d=filtered(), n=d.length, ch=d.filter(x=>x.churn_flag).length;
  const mrr=d.reduce((a,x)=>a+x.monthly_charges,0), lost=d.filter(x=>x.churn_flag).reduce((a,x)=>a+x.monthly_charges,0);
  const exposed=d.filter(x=>!x.churn_flag&&x.risk_score>=35).reduce((a,x)=>a+x.monthly_charges,0);
  const avg=a=>a.length?(a.reduce((s,x)=>s+x.tenure_months,0)/a.length).toFixed(1):"–";
  const tk=n?(d.reduce((s,x)=>s+x.support_tickets,0)/n).toFixed(1):"–";
  document.getElementById('count').textContent=`${n} of ${DATA.length} customers shown`;
  const k=[["Customers",n,""],["Churn rate",n?pct(ch/n):"–",`${ch} churned`],["Retention rate",n?pct(1-ch/n):"–",`${n-ch} retained`],["MRR",money(mrr),"monthly recurring revenue"],
    ["Revenue at risk",money(lost),n?pct(mrr?lost/mrr:0)+" of MRR · "+money(lost*12)+"/yr run-rate":""],["Exposed MRR",money(exposed),"retained, risk score ≥ 35"],
    ["Avg tenure",avg(d)+" mo","churned "+avg(d.filter(x=>x.churn_flag))+" · retained "+avg(d.filter(x=>!x.churn_flag))],["Avg tickets",tk,"per customer"]];
  document.getElementById('kpis').innerHTML=k.map(([a,b,c])=>`<div class="kpi"><span>${a}</span><b>${b}</b><small>${c}</small></div>`).join('');
  document.getElementById('insight').innerHTML = !n?"No customers match these filters.":
    ch===n&&n>0?`<b>Every customer in this view (${n}) churned.</b> Month-to-Month, short-tenure, high-ticket groups are the first to contact; ${money(lost)} of monthly revenue has already left.`:
    ch===0?`<b>No customer in this view churned (${n}).</b> Committed contracts and long tenures show no churn in this sample.`:
    `<b>${pct(ch/n)} of the ${n} customers churned</b>, taking ${money(lost)} (${pct(lost/mrr)}) of monthly revenue with them. Use the filters to see which groups drive it.`;
  stackBars('ch-contract',groupRows(d,'contract_type',opts.contract));
  stackBars('ch-tenure',groupRows(d,'tenure_band',TEN));
  stackBars('ch-pay',groupRows(d,'payment_method',opts.pay));
  stackBars('ch-rev',opts.contract.filter(o=>d.some(x=>x.contract_type===o)).map(o=>{const g=d.filter(x=>x.contract_type===o);const c=g.filter(x=>x.churn_flag).reduce((a,x)=>a+x.monthly_charges,0),t=g.reduce((a,x)=>a+x.monthly_charges,0);return{label:o,chu:c,ret:t-c,text:`${money(c)} lost`};}));
  const tix=[...new Set(d.map(x=>x.support_tickets))].sort((a,b)=>a-b);
  stackBars('ch-tix',tix.map(t=>{const g=d.filter(x=>x.support_tickets===t);const c=g.filter(x=>x.churn_flag).length;return{label:t+(t===1?" ticket":" tickets"),chu:c,ret:g.length-c};}));
  stackBars('ch-seg',groupRows(d,'segment',["New & High-Friction","Established Month-to-Month","Committed Mid-Term","Committed Long-Term"]));
  const rows=[...d].sort((a,b)=>b.risk_score-a.risk_score||a.customer_id.localeCompare(b.customer_id));
  document.getElementById('tbl').innerHTML='<thead><tr><th>Customer</th><th>Segment</th><th>Contract</th><th>Tenure (mo)</th><th>Tickets</th><th>Payment</th><th>Monthly</th><th>Risk score</th><th>Band</th><th>Churned</th></tr></thead><tbody>'+
    rows.map(x=>`<tr><td>${x.customer_id}</td><td>${x.segment}</td><td>${x.contract_type}</td><td>${x.tenure_months}</td><td>${x.support_tickets}</td><td>${x.payment_method}</td><td>${money(x.monthly_charges)}</td><td>${x.risk_score}</td><td><span class="tag ${x.risk_band}">${x.risk_band}</span></td><td>${x.churn_flag?"Yes":"No"}</td></tr>`).join('')+'</tbody>';
}
render();
</script></body></html>"""
(ROOT / "03_Business_KPI_Dashboard" / "churn_dashboard.html").write_text(HTML.replace("__DATA__", data))
print("dashboard built")
