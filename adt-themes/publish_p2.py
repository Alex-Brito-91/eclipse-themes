"""Gera os metadados p2 (content.jar/artifacts.jar) do update site em ../docs.

Uso (dentro de adt-themes/):  python publish_p2.py

Rode depois de build_site.py (ou de gen_default.py). Usa o publicador p2 do
proprio Eclipse instalado. Defina ECLIPSE_HOME se ele estiver em outro lugar.
Os metadados guardam a soma de verificacao dos jars: sempre gere-os a partir
dos jars que serao publicados.
"""
import os
import shutil
import subprocess
import sys

ECLIPSE_HOME = os.environ.get("ECLIPSE_HOME", r"C:\Program Files\Eclipse_2026-03")
ECLIPSEC = os.path.join(ECLIPSE_HOME, "eclipsec.exe")
NAME = "GUI Themes"
FEATURE_ID, VERSION = "com.brito.gui.theme", "1.0.0"
CATEGORY, CATEGORY_LABEL = "brito", "brito"
CATEGORY_DESC = "Temas customizados para Eclipse/ADT"

here = os.path.dirname(os.path.abspath(__file__))
docs = os.path.abspath(os.path.join(here, "..", "docs"))
tmp = os.path.abspath(os.path.join(here, "..", "_p2tmp"))

if not os.path.isfile(ECLIPSEC):
    sys.exit("eclipsec.exe nao encontrado. Defina ECLIPSE_HOME.")

shutil.rmtree(tmp, ignore_errors=True)
os.makedirs(os.path.join(tmp, "src", "features"))
os.makedirs(os.path.join(tmp, "src", "plugins"))
jar = "%s_%s.jar" % (FEATURE_ID, VERSION)
shutil.copy(os.path.join(docs, "features", jar), os.path.join(tmp, "src", "features"))
shutil.copy(os.path.join(docs, "plugins", jar), os.path.join(tmp, "src", "plugins"))

with open(os.path.join(tmp, "category.xml"), "w", encoding="utf-8", newline="\n") as f:
    f.write("""<?xml version="1.0" encoding="UTF-8"?>
<site>
   <feature id="%s" version="%s">
      <category name="%s"/>
   </feature>
   <category-def name="%s" label="%s">
      <description>%s</description>
   </category-def>
</site>
""" % (FEATURE_ID, VERSION, CATEGORY, CATEGORY, CATEGORY_LABEL, CATEGORY_DESC))


def uri(path):
    return "file:/" + path.replace("\\", "/")


out = os.path.join(tmp, "out")
ws = os.path.join(tmp, "ws")
base = [ECLIPSEC, "-nosplash", "-consoleLog", "-data", ws]

subprocess.check_call(base + [
    "-application", "org.eclipse.equinox.p2.publisher.FeaturesAndBundlesPublisher",
    "-metadataRepository", uri(out), "-metadataRepositoryName", NAME,
    "-artifactRepository", uri(out), "-artifactRepositoryName", NAME,
    "-source", os.path.join(tmp, "src"), "-compress", "-publishArtifacts", "-append"])

subprocess.check_call(base + [
    "-application", "org.eclipse.equinox.p2.publisher.CategoryPublisher",
    "-metadataRepository", uri(out),
    "-categoryDefinition", uri(os.path.join(tmp, "category.xml")),
    "-categoryQualifier", CATEGORY, "-compress"])

for name in ("content.jar", "artifacts.jar"):
    shutil.copy(os.path.join(out, name), os.path.join(docs, name))
for sub in ("features", "plugins"):
    shutil.copy(os.path.join(out, sub, jar), os.path.join(docs, sub, jar))

shutil.rmtree(tmp, ignore_errors=True)
print("OK: metadados p2 gerados em", docs)
