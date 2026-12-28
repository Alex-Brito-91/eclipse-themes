"""Aplica as cores de um tema (padrao: sky) sobre o tema Classic.

Uso (dentro de adt-themes/):  python gen_classic.py [cor]

Copia themes/<cor>/<cor>.css para themes/classic/classic.css, removendo:
  - o @import do tema Light;
  - as regras de aba (renderer/cantos/fill) que sobrescreviam a aba curva
    nativa do Classic. As cores das abas continuam via ColorDefinition
    (ACTIVE_TAB_BG_*, INACTIVE_TAB_BG_*, ACTIVE_NOFOCUS_TAB_BG_*).
Depois reescreve o plugin.xml e reconstroi o update site.
"""
import os
import re
import subprocess
import sys

CLASSIC_ID = "org.eclipse.e4.ui.css.theme.e4_classic"
cor = sys.argv[1] if len(sys.argv) > 1 else "sky"
src = "themes/%s/%s.css" % (cor, cor)
if not os.path.isfile(src):
    sys.exit("Cor invalida: " + cor)

with open(src, encoding="utf-8", errors="replace") as f:
    css = f.read()
css = re.sub(r"^@import[^\n]*\n", "", css, flags=re.M)

RULE = re.compile(r"([^{}]*)\{([^{}]*)\}")


def drop_tab_rules(m):
    head = re.sub(r"/\*.*?\*/", "", m.group(1), flags=re.S).strip()
    body = m.group(2)
    if head.startswith("ColorDefinition#"):
        return m.group(0)
    if "swt-tab-renderer" in body or "swt-selected-tab-fill" in body:
        comments = re.findall(r"/\*.*?\*/", m.group(1), flags=re.S)
        return "\n".join(comments)
    if head.startswith("CTabItem"):
        return ""
    return m.group(0)


css = RULE.sub(drop_tab_rules, css)


def color_of(name):
    m = re.search(
        r"ColorDefinition#org-eclipse-ui-workbench-%s\s*\{[^}]*?color\s*:\s*(#[0-9a-fA-F]{6})" % name, css)
    return m.group(1) if m else None


for end in ("START", "END"):
    active = color_of("ACTIVE_TAB_BG_" + end)
    if active and color_of("ACTIVE_NOFOCUS_TAB_BG_" + end) is None:
        css += ("\nColorDefinition#org-eclipse-ui-workbench-ACTIVE_NOFOCUS_TAB_BG_%s {\n"
                "\tcolor: %s;\n\teditable: false;\n}\n") % (end, active)

os.makedirs("themes/classic", exist_ok=True)
for name in os.listdir("themes/classic"):
    os.remove(os.path.join("themes/classic", name))
with open("themes/classic/classic.css", "w", encoding="utf-8", newline="\n") as f:
    f.write(css)

plugin = """<?xml version="1.0" encoding="UTF-8"?>
<?eclipse version="3.4"?>
<plugin>
   <extension point="org.eclipse.e4.ui.css.swt.theme">
      <stylesheet uri="themes/classic/classic.css">
         <themeid refid="%s"/>
      </stylesheet>
   </extension>
</plugin>
""" % CLASSIC_ID
with open("plugin.xml", "w", encoding="utf-8", newline="\n") as f:
    f.write(plugin)

subprocess.check_call([sys.executable, "build_site.py"])
print("Classic com a cor:", cor)
