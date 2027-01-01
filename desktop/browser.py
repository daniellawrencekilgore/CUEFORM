"""Build the portable local-only edition from the public studio and icon."""
from pathlib import Path
import base64
import hashlib

root = Path(__file__).resolve().parents[1]
html = (root / "Engine/CUEFORM.html").read_text(encoding="utf-8")
if 'Afterglow' not in html or 'Gym Monster' in html or html.count('"CUEFORM.png"') != 2:
    raise SystemExit("Check public demo and icon references before releasing.")
icon = base64.b64encode((root / "Engine/CUEFORM.png").read_bytes()).decode("ascii")
data = html.replace('"CUEFORM.png"', '"data:image/png;base64,' + icon + '"').encode("utf-8")
dest = root / "desktop/out/CUEFORM-Browser.html"
dest.parent.mkdir(exist_ok=True, parents=True)
dest.write_bytes(data)
checksum = hashlib.sha256(data).hexdigest() + "  " + dest.name + "\n"
dest.with_suffix(".html.sha256").write_bytes(checksum.encode("ascii"))
print(checksum.strip())
