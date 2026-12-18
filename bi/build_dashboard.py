from pathlib import Path
root=Path(__file__).resolve().parents[1]
template=(root/'bi/dashboard-template.html').read_text()
(root/'index.html').write_text(template.replace('__DATA__',(root/'data/dashboard-data.json').read_text()))
