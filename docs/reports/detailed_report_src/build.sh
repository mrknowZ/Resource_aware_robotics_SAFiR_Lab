#!/bin/bash
# Rebuild the detailed report: embed the chart PNGs into report.html, convert with LibreOffice to DOCX and PDF.
set -e; cd "$(dirname "$0")/../../.."
/home/holetown/ros2_env/bin/python3 - <<'PY'
import base64, re
from pathlib import Path
src = Path('docs/reports/detailed_report_src/report.html').read_text()
out = re.sub(r'\{\{IMG:([^}]+)\}\}', lambda m: f'<p><img src="data:image/png;base64,{base64.b64encode(Path(m.group(1)).read_bytes()).decode()}" width="600"></p>', src)
Path('/tmp/Detailed_Report_2026-09-29_to_10-04.html').write_text(out)
PY
soffice --headless --convert-to "docx:MS Word 2007 XML" --outdir docs/reports /tmp/Detailed_Report_2026-09-29_to_10-04.html
soffice --headless --convert-to pdf --outdir docs/reports /tmp/Detailed_Report_2026-09-29_to_10-04.html
