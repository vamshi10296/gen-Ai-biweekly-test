"""Render the assessment run as an offline, printable HTML report."""
from html import escape
from pathlib import Path


def report(results, count):
    rows = []
    for i, item in enumerate(results, 1):
        pages = item["sources"]
        ref = f'Page {pages[0]}' if pages else 'No source'
        style = 'found' if pages else 'absent'
        rows.append(f"""<article class="{style}">
        <b>Q{i}</b><div><h2>{escape(item['question'])}</h2>
        <p>{escape(item['answer'])}</p></div><small>{ref}</small></article>""")
    html = """<!DOCTYPE html><html lang="en"><meta charset="utf-8">
    <meta name="viewport" content="width=device-width,initial-scale=1">
    <title>X9 | Assessment results</title>
    <style>
    *{box-sizing:border-box}
    body{margin:0;background:#f2f6f7;color:#132f3d;font:16px/1.45 system-ui,sans-serif}
    main{max-width:1120px;margin:32px auto;padding:0 24px}
    header{background:#103443;color:white;border-radius:14px 14px 0 0;padding:24px 32px}
    header b{color:#8ee3cd;font:600 13px monospace;letter-spacing:2px}
    h1{font-size:30px;letter-spacing:-.7px;margin:5px 0 8px}
    header div{font-size:15px;color:#c3dce4}
    article{background:white;padding:20px 30px;display:grid;grid-template-columns:38px 1fr 94px;
            gap:12px;border-bottom:1px solid #dce6e7;break-inside:avoid}
    article:last-child{border-radius:0 0 14px 14px}
    h2{font-size:16px;margin:0;font-weight:650}
    article b{font:600 16px/1.5 monospace;color:#427483}
    small{justify-self:end;background:#e0f5ee;font-weight:650;color:#03644d;
          border-radius:6px;padding:4px 9px;align-self:start}
    p{color:#075f51;margin:7px 0 0}
    .absent small,.absent p{color:#5d6c79}
    .absent small{background:#f1f4f6}
    .absent p{font-family:monospace}
    @media(max-width:650px){article{grid-template-columns:1fr;padding:18px}small{justify-self:start}}
    </style><main><header><b>AEROVANTAGE X9 &nbsp; / &nbsp; PROJECT 03</b>
    <h1>Manual assistant &middot; Assessment results</h1>"""
    html += f"<div>50 PDF pages &nbsp; / &nbsp; {count} chunks &nbsp; / &nbsp; ChromaDB &nbsp; / &nbsp; {sum(bool(r['sources']) for r in results)} cited answers</div></header>"
    Path(__file__).with_name("assessment.html").write_text(
        html + "".join(rows) + "</main></html>", encoding="utf-8")
