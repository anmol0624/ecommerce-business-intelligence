from pathlib import Path
root=Path(__file__).resolve().parents[1]
html=(root/'src/dashboard.html').read_text()
data=(root/'outputs/dashboard_data.json').read_text().replace('</','<\\/')
(root/'outputs/dashboard.html').write_text(html.replace('__DATA__',data))
