"""Builds dashboard/index.html (self-contained, works offline and on GitHub Pages) with a written insight beside every visual."""
from pathlib import Path
import json, pandas as pd
ROOT = Path(__file__).resolve().parent.parent
sc = pd.read_csv(ROOT / "data/customer_churn_scored.csv")
cols = ["customer_id", "tenure_months", "tenure_band", "subscription_type", "monthly_charges", "contract_type", "support_tickets", "payment_method", "churn_flag", "risk_score", "risk_band", "segment"]
sc["ticket_band"] = pd.cut(sc.support_tickets, [-1, 0, 2, 4, 99], labels=["0 tickets", "1-2 tickets", "3-4 tickets", "5+ tickets"]).astype(str)
data = json.dumps(sc[cols + ["ticket_band"]].to_dict("records"))
HTML = r"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Customer Churn KPI Dashboard</title>
<style>
:root{--bg:#f4f6f9;--card:#fff;--ink:#1b2430;--mute:#5b6675;--line:#dde3ea;--ret:#0072B2;--chu:#D55E00;--acc:#1F3A5F;--note:#fff8ea;--noteb:#E69F00}
@media (prefers-color-scheme:dark){:root{--bg:#10151c;--card:#19212b;--ink:#e8edf3;--mute:#9aa7b6;--line:#2c3744;--ret:#56B4E9;--chu:#E69F00;--acc:#9cc3ec;--note:#241f12;--noteb:#E69F00}}
*{box-sizing:border-box}body{margin:0;font:15px/1.5 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;background:var(--bg);color:var(--ink)}
header{background:var(--acc);color:#fff;padding:20px 24px}header h1{margin:0 0 4px;font-size:22px}header p{margin:0;font-size:14px;opacity:.92}
@media (prefers-color-scheme:dark){header{color:#0b1118}}
main{max-width:1200px;margin:0 auto;padding:18px}
.filters{display:flex;flex-wrap:wrap;gap:14px;align-items:flex-end;background:var(--card);border:1px solid var(--line);border-radius:10px;padding:14px 16px;margin-bottom:16px;position:sticky;top:0;z-index:5}
.filters label{display:flex;flex-direction:column;font-size:12px;color:var(--mute);gap:4px;font-weight:600}
select,button{font:inherit;padding:7px 10px;border-radius:7px;border:1px solid var(--line);background:var(--card);color:var(--ink);min-width:160px}
button{cursor:pointer;min-width:0;font-weight:600}:focus-visible{outline:3px solid var(--chu);outline-offset:2px}
.kpis{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:12px;margin-bottom:16px}
.kpi{background:var(--card);border:1px solid var(--line);border-left:5px solid var(--acc);border-radius:10px;padding:10px 14px}.kpi span{display:block;font-size:11px;color:var(--mute);font-weight:700;letter-spacing:.03em}
.kpi b{display:block;font-size:25px;margin-top:2px}.kpi small{color:var(--mute);font-size:12px}
.panel{display:grid;grid-template-columns:minmax(0,1.35fr) minmax(0,1fr);gap:0;background:var(--card);border:1px solid var(--line);border-radius:10px;margin-bottom:14px;overflow:hidden}
.panel .viz{padding:14px 18px}.panel h2{font-size:16px;margin:0 0 2px}.panel p.sub{margin:0 0 8px;color:var(--mute);font-size:12px}
.insight{background:var(--note);border-left:5px solid var(--noteb);padding:14px 18px;font-size:14px}.insight h3{margin:0 0 6px;font-size:12px;letter-spacing:.05em;color:var(--chu);text-transform:uppercase}
.insight p{margin:0 0 8px}.insight .now{border-top:1px dashed var(--line);padding-top:8px;color:var(--mute);font-size:13px}
@media (max-width:820px){.panel{grid-template-columns:1fr}.insight{border-left:0;border-top:5px solid var(--noteb)}}
.row{display:grid;grid-template-columns:150px 1fr 100px;gap:8px;align-items:center;margin:7px 0;font-size:13px}
.bar{display:flex;height:22px;border-radius:5px;overflow:hidden;background:var(--line)}.bar i{display:block;height:100%}.bar .r{background:var(--ret)}.bar .c{background:var(--chu)}
.lab{overflow:hidden;text-overflow:ellipsis;white-space:nowrap}.val{text-align:right;color:var(--mute);font-variant-numeric:tabular-nums}
.legend{display:flex;gap:16px;font-size:12px;color:var(--mute);margin:2px 0 14px}.legend i{display:inline-block;width:11px;height:11px;border-radius:3px;margin-right:5px;vertical-align:-1px}
table{width:100%;border-collapse:collapse;font-size:13px}th,td{padding:6px 8px;border-bottom:1px solid var(--line);text-align:left}th{color:var(--mute);font-size:12px}
.tag{padding:2px 8px;border-radius:12px;font-size:12px;font-weight:700}.High{background:var(--chu);color:#fff}.Medium{background:#E69F00;color:#000}.Low{background:var(--ret);color:#fff}
@media (prefers-color-scheme:dark){.High,.Low{color:#0b1118}}
.card{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:14px 18px;margin-bottom:14px}.scroll{overflow-x:auto}
.note{color:var(--mute);font-size:12px;margin:10px 0 24px}.empty{color:var(--mute);padding:14px 0}
</style></head><body>
<header><h1>Customer Churn KPI Dashboard</h1><p>Churn · retention · revenue at risk · tenure · customer segments — 15 synthetic customers, currency assumed INR</p></header>
<main>
<section class="filters" aria-label="Filters">
<label>Contract type<select id="f-contract"></select></label><label>Tenure band<select id="f-tenure"></select></label><label>Payment method<select id="f-pay"></select></label>
<button id="reset" type="button">Reset</button><span id="count" role="status" aria-live="polite" style="color:var(--mute);font-size:13px"></span></section>
<section class="kpis" id="kpis" aria-label="Key performance indicators"></section>
<div class="legend" aria-hidden="true"><span><i style="background:var(--ret)"></i>Retained</span><span><i style="background:var(--chu)"></i>Churned</span></div>
<div id="panels"></div>
<section class="card"><h2 style="font-size:16px;margin:0 0 2px">Customer list with risk score</h2><p class="sub" style="margin:0 0 8px;color:var(--mute);font-size:12px">Sorted by risk score. Score = contract (max 40) + tenure (max 30) + support tickets (max 30); High ≥ 60, Medium 35–59, Low &lt; 35.</p><div class="scroll"><table id="tbl"></table></div></section>
<p class="note"><b>KPI definitions:</b> churn rate = churned ÷ customers · retention = 1 − churn rate · MRR = sum of monthly charges · revenue at risk = MRR of churned customers (monthly run-rate already lost, not a forecast) · exposed MRR = MRR of retained customers with risk score ≥ 35 · avg tenure shown for churned vs retained. <b>Caution:</b> 15 customers only, so groups hold 1–8 people; findings describe association, not cause.</p>
</main>
<script>
const DATA=__DATA__;
const TEN=["0-6 months","7-12 months","13-24 months","25+ months"],CON=["Month-to-Month","One Year","Two Year"],PAY=[...new Set(DATA.map(d=>d.payment_method))].sort(),
TIX=["0 tickets","1-2 tickets","3-4 tickets","5+ tickets"],SEG=["New & High-Friction","Established Month-to-Month","Committed Mid-Term","Committed Long-Term"];
const PANELS=[
{id:"contract",title:"Churn by contract type",sub:"Customers per group; orange part = churned",key:"contract_type",order:CON,
 text:["Every Month-to-Month customer (7 of 7) churned, while none of the 8 customers on One-Year or Two-Year contracts did. Contract type is the clearest dividing line in the data.","Caution: customers who already plan to stay may simply choose longer contracts — this is association, not cause."]},
{id:"tenure",title:"Churn by tenure band",sub:"Months since signup",key:"tenure_band",order:TEN,
 text:["All 6 customers in their first 12 months churned and none with more than 24 months did. Churn happens early, so the first year is where retention effort pays off.","Tenure overlaps with contract type here, so the two effects cannot be separated with 15 customers."]},
{id:"pay",title:"Churn by payment method",sub:"Read with care — overlaps with contract type",key:"payment_method",order:PAY,
 text:["UPI (3 of 4) and Debit Card (2 of 2) look risky; Bank Transfer (0 of 3) looks safe. But every UPI and debit-card churner is on a month-to-month contract.","Treat payment method as a symptom of contract type, not a driver. Groups of 2–6 are too small to rely on."]},
{id:"rev",title:"Monthly revenue kept vs lost",sub:"₹ per month by contract type; orange = revenue of churned customers",key:"contract_type",order:CON,mode:"rev",
 text:["All ₹409.93 of lost monthly revenue sits in Month-to-Month accounts (32.3% of total MRR). Two-Year accounts bring in the most revenue and lost none.","Protect them with good service rather than discounts. Revenue at risk is revenue already lost, not a forecast."]},
{id:"tix",title:"Churn by support tickets",sub:"Tickets raised per customer",key:"ticket_band",order:TIX,
 text:["Everyone with 3 or more tickets churned (7 of 7) and nobody with 0–2 tickets did. A rising ticket count is an early-warning sign worth acting on.","The file has no dates, so we cannot tell whether tickets caused churn or were a symptom of an unhappy customer."]},
{id:"seg",title:"Churn by behaviour segment",sub:"Rule-based segments (contract, tenure, tickets)",key:"segment",order:SEG,
 text:["The two Month-to-Month segments (7 customers) hold all the churn. 'New & High-Friction' — month-to-month, 6 months or less, 4+ tickets — is the first group to call.","Committed Long-Term customers pay the most and none left: light-touch care, no discounts."]}];
document.getElementById("panels").innerHTML=PANELS.map(p=>`<section class="panel"><div class="viz"><h2>${p.title}</h2><p class="sub">${p.sub}</p><div id="v-${p.id}"></div></div><aside class="insight" aria-label="Insight: ${p.title}"><h3>Insight</h3>${p.text.map(t=>`<p>${t}</p>`).join("")}<p class="now" id="n-${p.id}"></p></aside></section>`).join("");
const sel={contract:"f-contract",tenure:"f-tenure",pay:"f-pay"},keys={contract:"contract_type",tenure:"tenure_band",pay:"payment_method"},opts={contract:CON,tenure:TEN,pay:PAY};
for(const k in sel){const s=document.getElementById(sel[k]);s.innerHTML='<option value="">All</option>'+opts[k].map(o=>`<option>${o}</option>`).join("");s.addEventListener("change",render)}
document.getElementById("reset").onclick=()=>{for(const k in sel)document.getElementById(sel[k]).value="";render()};
const money=v=>"₹"+v.toLocaleString("en-IN",{minimumFractionDigits:2,maximumFractionDigits:2}),pct=v=>(100*v).toFixed(1)+"%";
const filtered=()=>DATA.filter(d=>{for(const k in sel){const v=document.getElementById(sel[k]).value;if(v&&d[keys[k]]!==v)return false}return true});
function drawPanel(p,d){
  const rows=p.order.filter(o=>d.some(x=>x[p.key]===o)).map(o=>{const g=d.filter(x=>x[p.key]===o),c=g.filter(x=>x.churn_flag);
    if(p.mode==="rev"){const lost=c.reduce((a,x)=>a+x.monthly_charges,0),tot=g.reduce((a,x)=>a+x.monthly_charges,0);return{label:o,chu:lost,ret:tot-lost,text:money(lost)+" lost",n:g.length,rate:tot?lost/tot:0}}
    return{label:o,chu:c.length,ret:g.length-c.length,text:`${pct(c.length/g.length)} · ${c.length}/${g.length}`,n:g.length,rate:c.length/g.length}});
  const el=document.getElementById("v-"+p.id);
  if(!rows.length){el.innerHTML='<div class="empty">No customers match the filters</div>';document.getElementById("n-"+p.id).textContent="";return}
  const max=Math.max(...rows.map(r=>r.ret+r.chu))||1;
  el.innerHTML=rows.map(r=>{const t=r.ret+r.chu;return`<div class="row" role="img" aria-label="${r.label}: ${r.text}"><span class="lab" title="${r.label}">${r.label}</span><div class="bar" style="width:${Math.max(t/max*100,2)}%"><i class="r" style="width:${t?r.ret/t*100:0}%"></i><i class="c" style="width:${t?r.chu/t*100:0}%"></i></div><span class="val">${r.text}</span></div>`}).join("");
  const mx=Math.max(...rows.map(r=>r.rate)),tops=rows.filter(r=>Math.abs(r.rate-mx)<1e-9),all=d.length;
  const names=tops.length>3?`${tops.length} groups tied`:tops.map(t=>t.label).join(" and ");
  const what=p.mode==="rev"?`share of revenue lost is ${pct(mx)} (${names})`:`churn rate is ${pct(mx)} (${names}${tops.length>1?", tied":""})`;
  document.getElementById("n-"+p.id).innerHTML=mx>0?`<b>In the current view (${all} customer${all>1?"s":""}):</b> the highest ${what}.`:`<b>In the current view (${all} customer${all>1?"s":""}):</b> no churn in any group shown.`;
}
function render(){
  const d=filtered(),n=d.length,ch=d.filter(x=>x.churn_flag).length,mrr=d.reduce((a,x)=>a+x.monthly_charges,0),lost=d.filter(x=>x.churn_flag).reduce((a,x)=>a+x.monthly_charges,0);
  const exp=d.filter(x=>!x.churn_flag&&x.risk_score>=35).reduce((a,x)=>a+x.monthly_charges,0),avg=a=>a.length?(a.reduce((s,x)=>s+x.tenure_months,0)/a.length).toFixed(1):"–";
  document.getElementById("count").textContent=`${n} of ${DATA.length} customers shown`;
  const k=[["CUSTOMERS",n,"in current filter"],["CHURN RATE",n?pct(ch/n):"–",`${ch} churned`],["RETENTION RATE",n?pct(1-ch/n):"–",`${n-ch} retained`],["MRR",money(mrr),"monthly recurring revenue"],
  ["REVENUE AT RISK",money(lost),(mrr?pct(lost/mrr):"–")+" of MRR · "+money(lost*12)+"/yr run-rate"],["EXPOSED MRR",money(exp),"retained, risk score ≥ 35"],
  ["AVG TENURE (MONTHS)",avg(d),"churned "+avg(d.filter(x=>x.churn_flag))+" · retained "+avg(d.filter(x=>!x.churn_flag))],["AVG TICKETS",n?(d.reduce((s,x)=>s+x.support_tickets,0)/n).toFixed(1):"–","per customer"]];
  document.getElementById("kpis").innerHTML=k.map(([a,b,c])=>`<div class="kpi"><span>${a}</span><b>${b}</b><small>${c}</small></div>`).join("");
  PANELS.forEach(p=>drawPanel(p,d));
  const rows=[...d].sort((a,b)=>b.risk_score-a.risk_score||a.customer_id.localeCompare(b.customer_id));
  document.getElementById("tbl").innerHTML='<thead><tr><th>Customer</th><th>Segment</th><th>Contract</th><th>Tenure (mo)</th><th>Tickets</th><th>Payment</th><th>Monthly</th><th>Risk</th><th>Band</th><th>Churned</th></tr></thead><tbody>'+rows.map(x=>`<tr><td>${x.customer_id}</td><td>${x.segment}</td><td>${x.contract_type}</td><td>${x.tenure_months}</td><td>${x.support_tickets}</td><td>${x.payment_method}</td><td>${money(x.monthly_charges)}</td><td>${x.risk_score}</td><td><span class="tag ${x.risk_band}">${x.risk_band}</span></td><td>${x.churn_flag?"Yes":"No"}</td></tr>`).join("")+"</tbody>";
}
render();
</script></body></html>"""
(ROOT / "dashboard/index.html").write_text(HTML.replace("__DATA__", data)); print("html built")
