#!/usr/bin/env python3
"""
Descarga un snapshot de catálogo Mercadona de un dataset comunitario en Hugging Face.
No es una API oficial de Mercadona. Genera catalogo.json para importar en la PWA.
Uso: python3 tools/sync_catalog.py [--out catalogo.json] [--limit 0]
"""
import argparse, json, time, urllib.request, urllib.error
from datetime import datetime, timezone

BASE = "https://huggingface.co/datasets/manurruis/mercadona-catalog/resolve/main/"
API = "https://huggingface.co/api/datasets/manurruis/mercadona-catalog/tree/main?recursive=true&expand=false"
UA = "CompraPWA-catalog-sync/1.0 (personal use)"

def get_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=40) as r:
        return json.loads(r.read().decode("utf-8"))

def download_json(path):
    return get_json(BASE + path)

def walk_categories(node, parent=""):
    out=[]
    if isinstance(node, list):
        for x in node: out.extend(walk_categories(x,parent))
    elif isinstance(node, dict):
        name=node.get("name") or node.get("display_name") or node.get("title") or parent or "Otros"
        children=node.get("categories") or node.get("children") or node.get("subcategories")
        if children:
            out.extend(walk_categories(children,name))
        else:
            out.append({"id":str(node.get("id",name)), "name":str(name)})
    return out

def normalize(p, category="Otros"):
    price=p.get("price")
    if price is None and isinstance(p.get("price_instructions"),dict):
        price=p["price_instructions"].get("unit_price") or p["price_instructions"].get("price")
    try: price=float(price or 0)
    except (TypeError,ValueError): price=0
    image=p.get("thumbnail") or p.get("image") or p.get("image_url") or ""
    if isinstance(image,dict): image=image.get("url") or image.get("src") or ""
    return {
        "id":str(p.get("id") or p.get("product_id") or p.get("ean") or ""),
        "name":str(p.get("display_name") or p.get("name") or p.get("title") or "Producto"),
        "category":str(p.get("category_name") or p.get("category") or category),
        "price":price,
        "format":str(p.get("format") or p.get("size") or ""),
        "ean":str(p.get("ean") or p.get("barcode") or p.get("gtin") or ""),
        "image":str(image)
    }

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--out",default="catalogo.json")
    ap.add_argument("--limit",type=int,default=0,help="Limitar productos para pruebas; 0 = todos")
    ap.add_argument("--delay",type=float,default=0.08)
    args=ap.parse_args()
    print("Consultando índice comunitario de catálogo…")
    tree=get_json(API)
    paths=[x.get("path","") for x in tree if isinstance(x,dict)]
    product_paths=[p for p in paths if p.startswith("products/") and p.endswith(".json")]
    if not product_paths:
        raise SystemExit("No se encontraron archivos products/*.json. Comprueba el dataset o su estructura.")
    if args.limit: product_paths=product_paths[:args.limit]
    categories=[]
    try:
        catdata=download_json("categories.json")
        categories=walk_categories(catdata)
    except Exception as e:
        print("Aviso: no se pudo descargar categories.json:",e)
    print(f"Descargando {len(product_paths)} fichas…")
    products=[]
    for n,path in enumerate(product_paths,1):
        try:
            raw=download_json(path)
            if isinstance(raw,dict):
                p=normalize(raw)
                if p["id"] and p["name"]: products.append(p)
        except (urllib.error.URLError,TimeoutError,ValueError) as e:
            print(f"[{n}/{len(product_paths)}] omitido {path}: {e}")
        if args.delay: time.sleep(args.delay)
        if n%100==0: print(f"  {n}/{len(product_paths)} · válidos {len(products)}")
    if not products: raise SystemExit("No se descargó ningún producto.")
    result={"source":"Dataset comunitario manurruis/mercadona-catalog (no oficial)","updated_at":datetime.now(timezone.utc).isoformat(),"categories":categories,"products":products}
    with open(args.out,"w",encoding="utf-8") as f: json.dump(result,f,ensure_ascii=False,separators=(",",":"))
    print(f"OK: {len(products)} productos guardados en {args.out}")
    print("En la PWA: Catálogo → Importar catálogo JSON → selecciona el archivo generado.")

if __name__=="__main__": main()
