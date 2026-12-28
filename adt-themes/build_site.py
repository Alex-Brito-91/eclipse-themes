"""Reconstroi o update site (features/ + plugins/) a partir dos fontes.

Uso (dentro de adt-themes/):  python build_site.py
"""
import os
import shutil
import zipfile

ID, VER = "com.brito.gui.theme", "1.0.0"


def add_dir(z, d, arc):
    for root, _, files in os.walk(d):
        for f in files:
            p = os.path.join(root, f)
            name = os.path.join(arc, os.path.relpath(p, d)).replace(os.sep, "/")
            z.write(p, name)


os.makedirs("plugins", exist_ok=True)
os.makedirs("features", exist_ok=True)

# Plugin (bundle) -> plugins/<id>_<ver>.jar
with zipfile.ZipFile("plugins/%s_%s.jar" % (ID, VER), "w", zipfile.ZIP_DEFLATED) as z:
    z.write("META-INF/MANIFEST.MF", "META-INF/MANIFEST.MF")
    z.write("plugin.xml", "plugin.xml")
    add_dir(z, "themes", "themes")

# Feature -> features/<id>_<ver>.jar (apenas feature.xml na raiz)
with zipfile.ZipFile("features/%s_%s.jar" % (ID, VER), "w", zipfile.ZIP_DEFLATED) as z:
    z.write("feature.xml", "feature.xml")

# content.jar/artifacts.jar antigos descreviam so a feature (sem o plugin).
# Sem eles, o Eclipse le o site.xml classico (feature + plugin).
for f in ("content.jar", "artifacts.jar"):
    if os.path.exists(f):
        os.remove(f)

# Copia o update site para ../docs (GitHub Pages)
docs = os.path.join("..", "docs")
shutil.rmtree(docs, ignore_errors=True)
os.makedirs(docs)
shutil.copytree("plugins", os.path.join(docs, "plugins"))
shutil.copytree("features", os.path.join(docs, "features"))
shutil.copy("site.xml", docs)
shutil.copy("index.html", docs)
open(os.path.join(docs, ".nojekyll"), "w").close()

print("OK")
