"""Makes the made-up scanned PDFs in tests/data (the files are committed; run again only to change them).
Needs Pillow with libtiff (pip install pillow): python tests/make_scan_samples.py tests/data

scan-clinic.pdf: a JPEG page and a grey bitmap page. scan-bw.pdf: a black-and-white bitmap page.
scan-fax.pdf: a CCITT Group 4 page and a Group 3 stencil page, with the expected pictures in scan-fax.expected.
scan-jbig2.pdf: a page in a format Hearthvault can't take apart."""
import io, struct, sys, zlib
from PIL import Image, ImageDraw, ImageFont
out = sys.argv[1]
def page_image(lines, mode):
    im = Image.new("L", (850, 1100), 255)
    d = ImageDraw.Draw(im)
    try:
        f = ImageFont.truetype("DejaVuSans.ttf", 28)
    except OSError:
        f = ImageFont.load_default()
    y = 80
    for t in lines:
        d.text((70, y), t, fill=0, font=f); y += 50
    return im.convert(mode) if mode != "L" else im
def pdf(images):
    objs, kids = [], []
    def add(b): objs.append(b); return len(objs)
    page_ids = []
    for img_obj in images:
        dict_, data = img_obj
        im_id = add(b"<<" + dict_ + b" /Length %d>>\nstream\n" % len(data) + data + b"\nendstream")
        content = b"q 612 0 0 792 0 0 cm /Im0 Do Q"
        c_id = add(b"<< /Length %d >>\nstream\n" % len(content) + content + b"\nendstream")
        page_ids.append(add(b"<< /Type /Page /Parent PAGES /MediaBox [0 0 612 792] /Resources << /XObject << /Im0 %d 0 R >> >> /Contents %d 0 R >>" % (im_id, c_id)))
    pages_id = len(objs) + 1
    objs = [o.replace(b"PAGES", b"%d 0 R" % pages_id) for o in objs]
    objs.append(b"<< /Type /Pages /Kids [" + b" ".join(b"%d 0 R" % i for i in page_ids) + b"] /Count %d >>" % len(page_ids))
    objs.append(b"<< /Type /Catalog /Pages %d 0 R >>" % pages_id)
    body, offs = b"%PDF-1.4\n", []
    for i, o in enumerate(objs, 1):
        offs.append(len(body)); body += b"%d 0 obj\n" % i + o + b"\nendobj\n"
    xref = len(body)
    body += b"xref\n0 %d\n0000000000 65535 f \n" % (len(objs) + 1) + b"".join(b"%010d 00000 n \n" % o for o in offs)
    body += b"trailer\n<< /Size %d /Root %d 0 R >>\nstartxref\n%d\n%%%%EOF\n" % (len(objs) + 1, len(objs), xref)
    return body
lines1 = ["SAMPLE CLINIC (made up)", "Patient: Robin Example", "Visit: 03/14/2025", "Lot # ZZ12345"]
lines2 = ["Page two", "Nothing real here."]
def jpeg(lines):
    b = io.BytesIO(); page_image(lines, "RGB").save(b, "JPEG", quality=70)
    return (b"/Type /XObject /Subtype /Image /Width 850 /Height 1100 /ColorSpace /DeviceRGB /BitsPerComponent 8 /Filter /DCTDecode", b.getvalue())
def gray(lines):
    im = page_image(lines, "L")
    return (b"/Type /XObject /Subtype /Image /Width 850 /Height 1100 /ColorSpace /DeviceGray /BitsPerComponent 8 /Filter /FlateDecode", zlib.compress(im.tobytes()))
def bw(lines):
    im = page_image(lines, "L").point(lambda v: 255 if v > 128 else 0).convert("1")
    raw = im.tobytes()   # 1 = white in PIL "1" mode packing
    inverted = bytes(255 - b for b in raw)   # store with 1 = black, and say Decode [1 0]
    return (b"/Type /XObject /Subtype /Image /Width 850 /Height 1100 /ColorSpace /DeviceGray /BitsPerComponent 1 /Decode [1 0] /Filter /FlateDecode", zlib.compress(inverted))
open(f"{out}/scan-clinic.pdf", "wb").write(pdf([jpeg(lines1), gray(lines2)]))
open(f"{out}/scan-bw.pdf", "wb").write(pdf([bw(lines1)]))

def strip(im, comp):
    b = io.BytesIO(); im.save(b, "TIFF", compression=comp, tiffinfo={278: im.height}); d = b.getvalue()
    off = struct.unpack("<I", d[4:8])[0]; n = struct.unpack("<H", d[off:off+2])[0]; tg = {}
    for i in range(n):
        t, typ, cnt, val = struct.unpack("<HHI4s", d[off+2+12*i:off+14+12*i])
        tg[t] = struct.unpack("<H" if typ == 3 else "<I", val[:2] if typ == 3 else val)[0]
    return d[tg[273]:tg[273]+tg[279]]
f = ImageFont.truetype("DejaVuSans.ttf", 22)
def page(lines, w=600, h=400):
    im = Image.new("1", (w, h), 1); d = ImageDraw.Draw(im)
    for i, t in enumerate(lines):
        d.text((30, 30 + 40 * i), t, fill=0, font=f)
    d.rectangle([30, h - 60, w - 30, h - 56], fill=0)
    return im
p1 = page(["IMMUNIZATION HISTORY (made up)", "Robin Example", "06/24/2011  1 of 5  Lot ZZ880AA"])
p2 = page(["Page two (made up)", "Lot QQ21B280AB"], 500, 300)
img1 = (b"/Type /XObject /Subtype /Image /Width 600 /Height 400 /ColorSpace /DeviceGray /BitsPerComponent 1 "
        b"/Filter /CCITTFaxDecode /DecodeParms << /K -1 /Columns 600 /Rows 400 /BlackIs1 true >>", strip(p1, "group4"))
img2 = (b"/Type /XObject /Subtype /Image /Width 500 /Height 300 /ImageMask true "
        b"/Filter /CCITTFaxDecode /DecodeParms << /K 0 /Columns 500 /BlackIs1 true >>", strip(p2, "group3"))
open(f"{out}/scan-fax.pdf", "wb").write(pdf([img1, img2]))
open(f"{out}/scan-fax.expected", "wb").write(zlib.compress(p1.tobytes() + p2.tobytes(), 9))
jb = (b"/Type /XObject /Subtype /Image /Width 600 /Height 400 /ColorSpace /DeviceGray /BitsPerComponent 1 "
      b"/Filter /JBIG2Decode", b"\x00" * 64)
open(f"{out}/scan-jbig2.pdf", "wb").write(pdf([jb]))
