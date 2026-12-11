#!/usr/bin/env python3
"""Embute as fontes (Lilita One, Montserrat 800) e as fotos base de mockup (fotos/*.webp) e gera estudio-camisas.html a partir de estudio.src.html."""
import base64
from pathlib import Path
d = Path(__file__).parent
s = (d / "estudio.src.html").read_text(encoding="utf-8")
for marca, arq in (("%%LILITA%%", "fontes/LilitaOne.woff2"), ("%%MONT%%", "fontes/Montserrat.woff2")):
    s = s.replace(marca, base64.b64encode((d / arq).read_bytes()).decode())
import json
fotos = {f.stem: "data:image/webp;base64," + base64.b64encode(f.read_bytes()).decode() for f in sorted((d / "fotos").glob("*.webp"))}
s = s.replace("%%FOTOS%%", json.dumps(fotos))
(d / "estudio-camisas.html").write_text(s, encoding="utf-8")
print("estudio-camisas.html gerado")
