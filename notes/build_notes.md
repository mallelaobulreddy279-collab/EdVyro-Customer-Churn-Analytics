# Build notes

## Decisions
* **Two formats, same numbers.** The task accepts a spreadsheet dashboard, so the Excel workbook is the core file. The HTML version is easier to publish as a link (GitHub Pages) and works on a phone.
* **Stacked bars of counts rather than percentages only.** With 15 customers, "100%" can mean 2 people or 7. Every bar shows the rate and the count (e.g. 100% · 7/7).
* **Colours:** blue and orange instead of green and red so the chart works for colour-blind readers; labels never rely on colour alone.
* **Revenue at risk** is defined as already-lost monthly revenue (see `kpi_definitions.md`), with exposed MRR as the forward-looking companion.
* **Payment method kept as a filter but flagged in the insight text** because it only looks predictive through its overlap with contract type.
* **Segment and risk score** come from the Task 04 rules, added to the data so the dashboard can show segments.

## Checks I ran
* Recalculated the Excel workbook in LibreOffice under four filter settings (All; Month-to-Month; 25+ months; Month-to-Month + 7-12 months + Credit Card). Customer counts, churn rates, MRR and revenue at risk matched the Python results, e.g. Month-to-Month → 7 customers, 100% churn, ₹409.93 at risk.
* Opened the HTML in a headless browser: no console errors; filters change the KPI cards, charts, insight footers and table together.
* Cross-checked every number in the written insights against `customer_churn_scored.csv`.

## Known limitations
* 15 customers: small groups, wide uncertainty, no causal claims.
* The written insight text describes the full dataset; only the one-line "In the current view" note under each HTML insight updates with the filters. In Excel the insight boxes are static text.
* In Excel the charts show counts and revenue; the churn-rate percentages are in the `Calc` sheet.
* Google Sheets may restyle the imported charts; check after upload.
* Currency is assumed to be INR (EdVyro field guide); the file has no currency symbol.
