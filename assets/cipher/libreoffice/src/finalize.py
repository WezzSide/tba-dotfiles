"""Round-trip every template through LibreOffice (UNO): recalculates Calc
formulas, fills the Writer table of contents, and stores each file again as a
template so it gets a thumbnail for the Template Manager.
Usage: soffice --headless --accept="pipe,name=tba;urp;" &  python3 finalize.py dist/templates"""
import sys, os, time, uno
from com.sun.star.beans import PropertyValue
def pv(n, v):
    p = PropertyValue(); p.Name = n; p.Value = v; return p
ctx = uno.getComponentContext()
res = ctx.ServiceManager.createInstanceWithContext("com.sun.star.bridge.UnoUrlResolver", ctx)
for _ in range(60):
    try:
        rc = res.resolve("uno:pipe,name=tba;urp;StarOffice.ComponentContext"); break
    except Exception: time.sleep(1)
desk = rc.ServiceManager.createInstanceWithContext("com.sun.star.frame.Desktop", rc)
FILTER = {".ott": "writer8_template", ".ots": "calc8_template", ".otp": "impress8_template"}
d = sys.argv[1]
for fn in sorted(os.listdir(d)):
    ext = os.path.splitext(fn)[1]
    if ext not in FILTER: continue
    url = uno.systemPathToFileUrl(os.path.abspath(os.path.join(d, fn)))
    doc = desk.loadComponentFromURL(url, "_blank", 0, (pv("Hidden", True), pv("AsTemplate", False)))
    if ext == ".ots": doc.calculateAll()
    if ext == ".ott":
        idx = doc.getDocumentIndexes()
        for i in range(idx.getCount()): idx.getByIndex(i).update()
    doc.storeToURL(url, (pv("FilterName", FILTER[ext]), pv("Overwrite", True)))
    doc.close(True); print("finalized", fn)
desk.terminate()
