"""Checks the page's QR code maker (qrMatrix in web/app.js) by reading its codes with a real QR reader.

Needs Node.js, numpy and a QR reader: zxing-cpp (pip install zxing-cpp), else OpenCV
(pip install opencv-python-headless), whose reader misses some dense version-10 codes that phones and zxing read,
so with OpenCV only versions 1-9 are read back. Skipped when they're missing.
Run by tests/smoke_test.py.
"""
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main():
    node = shutil.which("node")
    try:
        import numpy as np
    except ImportError:
        print("  skip QR test (needs numpy)")
        return 0
    try:
        import zxingcpp

        def read(img):
            found = zxingcpp.read_barcodes(img)
            return found[0].text if found else ""
        max_version = 10
    except ImportError:
        try:
            import cv2
        except ImportError:
            print("  skip QR test (needs zxing-cpp or OpenCV)")
            return 0
    
        def read(img):
            return detector.detectAndDecode(img)[0]
        max_version = 9
    if not node:
        print("  skip QR test (needs Node.js)")
        return 0
    src = (ROOT / "web" / "app.js").read_text(encoding="utf-8")
    block = re.search(r"// <qr>.*?// </qr>", src, re.S).group(0)
    # lengths that reach every version 1-10 (version 7 and up carry version blocks; 4 and up have several blocks)
    texts = ["http://192.168.1.23:8780", "http://hearthvault.local:8780", "A", "x" * 14, "y" * 26, "z" * 42,
             "w" * 62, "v" * 84, "u" * 106, "t" * 122, "s" * 152, "r" * 180, "q" * 213, "Café ✓ http://10.0.0.7:8780/"]
    script = block + "\nconst texts = " + json.dumps(texts) + ";\n" + \
        "console.log(JSON.stringify(texts.map(t => qrMatrix(t).map(r => r.map(c => c ? 1 : 0).join('')))));\n" + \
        "let tooLong = false; try { qrMatrix('p'.repeat(300)); } catch (e) { tooLong = true; }\n" + \
        "console.log(JSON.stringify(tooLong));\n"
    out = subprocess.run([node, "-e", script], capture_output=True, text=True, timeout=60)
    if out.returncode:
        print("  FAIL QR maker didn't run:", out.stderr[-500:])
        return 1
    lines = out.stdout.strip().splitlines()
    matrices, too_long = json.loads(lines[0]), json.loads(lines[1])
    failed = 0
    sizes = set()
    for text, rows in zip(texts, matrices):
        n = len(rows)
        sizes.add((n - 17) // 4)
        grid = np.array([[0 if c == "1" else 255 for c in r] for r in rows], dtype=np.uint8)
        img = np.full((n + 8, n + 8), 255, dtype=np.uint8)
        img[4:4 + n, 4:4 + n] = grid
        img = np.kron(img, np.ones((8, 8), dtype=np.uint8))
        if (n - 17) // 4 > max_version:
            continue
        got = read(img)
        ok = got == text
        failed += not ok
        print(f"  {'ok  ' if ok else 'FAIL'} version {(n - 17) // 4} ({len(text.encode())} bytes) reads back"
              + ("" if ok else f": got {got!r}"))
    ok = sizes == set(range(1, 11))
    failed += not ok
    print(f"  {'ok  ' if ok else 'FAIL'} every version 1-10 was made ({sorted(sizes)})")
    failed += not too_long
    print(f"  {'ok  ' if too_long else 'FAIL'} text too long for version 10 is refused")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
