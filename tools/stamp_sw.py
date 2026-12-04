#!/usr/bin/env python3
"""Set play/sw.js VERSION to a hash of the cached files, so phones pick up new versions. Run before every deploy."""
import hashlib, pathlib, re
PLAY = pathlib.Path(__file__).resolve().parents[1] / "play"
sw = (PLAY / "sw.js").read_text("utf-8")
files = re.findall(r"'\./([^']*)'", sw.split("];")[0])
h = hashlib.sha256()
for f in sorted(set(files)):
    p = PLAY / (f or "index.html")
    h.update(f.encode()); h.update(p.read_bytes())
ver = "dot-play-" + h.hexdigest()[:10]
(PLAY / "sw.js").write_text(re.sub(r"var VERSION = '[^']*';", f"var VERSION = '{ver}';", sw), "utf-8")
print(ver)
