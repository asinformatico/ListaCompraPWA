#!/usr/bin/env python3
"""Importa snapshots públicos OpenCesta. No consulta directamente supermercados."""
import json, urllib.request, tempfile, pathlib, zipfile, tarfile, datetime, math
import pyarrow.parquet as pq
ROOT=pathlib.Path(__file__).resolve().parents[1]
def fetch(url):
    with urllib.request.urlopen(urllib.request.Request(url,headers={"User-Agent":"Compra-PWA/2.0","Accept":"application/vnd.github+json"}),timeout=180) as r:
        return r.read()
def val(x):
    return "" if x is None else str(x)
def num(x):
    try:
        n=float(x)
        return n if math.isfinite(n) and n>=0 else None
    except (ValueError,TypeError): return None
def main():
    release=json.loads(fetch("https://api.github.com/repos/ruvelro/opencesta/releases/latest"))
    rows={}
    with tempfile.TemporaryDirectory() as tmp:
        base=pathlib.Path(tmp)
        for k,a in enumerate(release["assets"]):
            name=a["name"].lower()
            if not name.endswith((".parquet",".zip",".tar.gz",".tgz")): continue
            folder=base/str(k);folder.mkdir()
            path=folder/pathlib.Path(a["name"]).name
            path.write_bytes(fetch(a["browser_download_url"]))
            if zipfile.is_zipfile(path):
                with zipfile.ZipFile(path) as z:
                    for idx,n in enumerate(z.namelist()):
                        if n.endswith(".parquet"):
                            f=folder/str(idx)/n.replace("..","").lstrip("/")
                            f.parent.mkdir(parents=True,exist_ok=True);f.write_bytes(z.read(n))
            elif name.endswith((".tar.gz",".tgz")):
                with tarfile.open(path) as z:
                    for idx,m in enumerate(z.getmembers()):
                        if m.isfile() and m.name.endswith(".parquet"):
                            f=folder/str(idx)/m.name.replace("..","").lstrip("/")
                            f.parent.mkdir(parents=True,exist_ok=True);f.write_bytes(z.extractfile(m).read())
        for f in base.rglob("*.parquet"):
            table=pq.ParquetFile(f).read()
            partitions=dict(p.split("=",1) for p in f.parts if "=" in p)
            for r in table.to_pylist():
                chain=val(r.get("chain") or partitions.get("chain")).lower()
                zone=val(r.get("zone") or partitions.get("zone"))
                if not chain or not zone or (chain=="mercadona" and zone!="vlc1"): continue
                sku=val(r.get("sku") or r.get("product_id") or r.get("id"))
                name=val(r.get("display_name") or r.get("name"))
                price=num(r.get("unit_price"))
                date=val(r.get("captured_at") or r.get("date") or partitions.get("date"))
                if not sku or not name or price is None or price<=0: continue
                key=f"{chain}:{zone}:{sku}"
                if key in rows and rows[key]["date"]>date: continue
                rows[key]={"id":key,"sku":sku,"chain":chain,"zone":zone,"name":name,
                  "price":price,"reference_price":num(r.get("reference_price")),
                  "reference_format":val(r.get("reference_format")),
                  "category":val(r.get("category_name") or r.get("category") or "Otros"),
                  "format":val(r.get("format") or r.get("size") or r.get("package")),
                  "ean":val(r.get("ean") or r.get("gtin")),"image":val(r.get("image_url") or r.get("thumbnail")),
                  "date":date}
    if not rows: raise RuntimeError("Sin productos válidos: revisar esquema/assets OpenCesta")
    if len({r["chain"] for r in rows.values()})<2: raise RuntimeError("Snapshot no contiene dos cadenas")
    result={"source":"https://github.com/ruvelro/opencesta","license":"ODbL-1.0","date":release["tag_name"],"products":list(rows.values())}
    target=ROOT/"opencesta.json"
    temp=target.with_suffix(".tmp")
    temp.write_text(json.dumps(result,ensure_ascii=False,separators=(",",":")),encoding="utf-8")
    temp.replace(target)
    print("Productos:",len(rows),"Release:",release["tag_name"])
if __name__=="__main__": main()
