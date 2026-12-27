import datetime
from pathlib import Path
from db import get_glucose_by_date, get_insulin_by_date, get_avg_glucose
from hba1c import calc_hba1c, hba1c_tag

REPORT_DIR = Path.home() / "DiabetesReports"
REPORT_DIR.mkdir(exist_ok=True)

def generate_report_html(date_str):
    glucose_rows = get_glucose_by_date(date_str)
    insulin_rows = get_insulin_by_date(date_str)
    ref_date = datetime.datetime.strptime(date_str, "%Y-%m-%d").date()
    stats = {}
    if glucose_rows:
        vals = [r[1] for r in glucose_rows]
        stats = {'min': min(vals), 'max': max(vals), 'avg': sum(vals)/len(vals), 'count': len(vals)}
    rows_html = ""
    for label, days in [("1 jour", 1), ("7 jours", 7), ("30 jours", 30), ("90 jours", 90)]:
        avg, count = get_avg_glucose(days, ref_date)
        if avg is None:
            rows_html += f"<tr><td>{label}</td><td>—</td><td>—</td><td>0</td><td>—</td></tr>"
        else:
            hb = calc_hba1c(avg)
            tag = hba1c_tag(hb)
            color = {"good": "#27ae60", "ok": "#e67e22", "bad": "#e74c3c"}.get(tag, "#95a5a6")
            rows_html += f"<tr><td>{label}</td><td>{avg:.1f}</td><td style='color:{color};font-weight:bold'>{hb:.2f}%</td><td>{count}</td><td style='color:{color}'>{tag}</td></tr>"
    html_doc = f"""<!DOCTYPE html><html lang="fr"><head><meta charset="UTF-8"><title>Rapport {date_str}</title>
<style>body{{font-family:Tahoma,sans-serif;margin:20px}}table{{border-collapse:collapse;width:100%}}th,td{{border:1px solid #ccc;padding:8px;text-align:center}}th{{background:#3498db;color:#fff}}</style>
</head><body><h1>Rapport de suivi du diabète</h1><p>Date : <b>{date_str}</b></p>
<h2>Statistiques</h2><p>Lectures: {stats.get('count',0)} | Min: {stats.get('min',0):.1f} | Max: {stats.get('max',0):.1f} | Moyenne: {stats.get('avg',0):.1f}</p>
<h2>HbA1c estimée</h2><table><tr><th>Période</th><th>Moyenne</th><th>HbA1c</th><th>Lectures</th><th>Interp</th></tr>{rows_html}</table>
<p>Formule: HbA1c = (moyenne + 46.7) / 28.7</p></body></html>"""
    path = REPORT_DIR / f"diabetes_report_{date_str}.html"
    path.write_text(html_doc, encoding='utf-8')
    return path
