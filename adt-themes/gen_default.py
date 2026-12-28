"""Gera temas novos no seletor (Appearance > Theme), baseados no Default,
com as abas desenhadas pelo renderer nativo do Classic (swt-tab-renderer: null).

Uso (dentro de adt-themes/):  python gen_default.py

Para cada themes/<cor>/<cor>.css:
  - remove regras de aba do CTabRendering do Default (renderer, corner-radius,
    selected-tab-fill...), que nao valem para o renderer nativo;
  - garante ColorDefinition ACTIVE_NOFOCUS_TAB_BG_* (usadas pelo Classic);
  - substitui o bloco final GUI-CLASSIC-TABS pelas regras de aba do Classic.
Depois reescreve o plugin.xml (um <theme> por cor) e reconstroi o update site.
"""
import colorsys
import os
import re
import shutil
import subprocess
import sys

MARK_TABLE = "/* GUI-TABLE-BORDER */"
MARK_NEW = "/* GUI-CLASSIC-TABS */"
MARK_OLD = "/* GUI-CURVED-TABS */"

CLASSIC_TABS = MARK_NEW + """
.MPartStack {
	swt-tab-renderer: null;
	swt-selected-tabs-background: '#org-eclipse-ui-workbench-INACTIVE_TAB_BG_START' '#org-eclipse-ui-workbench-INACTIVE_TAB_BG_END' 100%;
	swt-simple: false;
	color: '#org-eclipse-ui-workbench-INACTIVE_TAB_TEXT_COLOR';
}

.MPartStack.active {
	swt-selected-tabs-background: '#org-eclipse-ui-workbench-ACTIVE_TAB_BG_START' '#org-eclipse-ui-workbench-ACTIVE_TAB_BG_END' 100%;
}

.MPartStack.active.noFocus {
	swt-selected-tabs-background: '#org-eclipse-ui-workbench-ACTIVE_NOFOCUS_TAB_BG_START' '#org-eclipse-ui-workbench-ACTIVE_NOFOCUS_TAB_BG_END' 100%;
}

CTabFolder.MArea {
	swt-tab-renderer: null;
	swt-simple: false;
}
"""

RULE = re.compile(r"((?:/\*(?:(?!\*/).)*\*/\s*)*)([^{}/][^{}]*)\{([^{}]*)\}", re.S)
TAB_PROPS = ("swt-tab-renderer", "swt-selected-tab-fill", "swt-corner-radius",
             "swt-outer-keyline-color", "swt-inner-keyline-color", "swt-unselected-tabs-color")


def strip_tab_rules(css):
    def repl(m):
        sel = re.sub(r"/\*.*?\*/", "", m.group(2), flags=re.S).strip()
        if sel.startswith("ColorDefinition#"):
            return m.group(0)
        if sel.startswith("CTabFolder") and any(p in m.group(3) for p in TAB_PROPS):
            return ""
        return m.group(0)
    return RULE.sub(repl, css)


def color_of(css, name):
    m = re.search(r"ColorDefinition#org-eclipse-ui-workbench-%s\s*\{[^}]*?color\s*:\s*(#[0-9a-fA-F]{6})" % name, css)
    return m.group(1) if m else None


TABLE_BORDER = (
    MARK_TABLE + "\n"
    "Tree,\n"
    "Table {\n"
    "\tborder-width: 1px;\n"
    "\tborder-style: solid;\n"
    "\tborder-color: %s;\n"
    "}\n\n"
    "Tree TreeColumn,\n"
    "Table TableColumn {\n"
    "\tborder-color: %s;\n"
    "}\n\n"
)


def darker(hexcolor, factor=0.68):
    r, g, b = (int(hexcolor[i:i + 2], 16) / 255 for i in (1, 3, 5))
    h, l, sat = colorsys.rgb_to_hls(r, g, b)
    r, g, b = colorsys.hls_to_rgb(h, l * factor, min(1.0, sat * 1.05))
    return "#%02X%02X%02X" % (round(r * 255), round(g * 255), round(b * 255))


def table_border_block(css):
    base = color_of(css, "ACTIVE_TAB_BG_END") or "#B0B0B0"
    c = darker(base)
    return TABLE_BORDER % (c, c)


def process(css):
    css = css.split(MARK_OLD)[0].split(MARK_TABLE)[0].split(MARK_NEW)[0]
    css = strip_tab_rules(css)
    for end in ("START", "END"):
        active = color_of(css, "ACTIVE_TAB_BG_" + end)
        if active and color_of(css, "ACTIVE_NOFOCUS_TAB_BG_" + end) is None:
            css = css.rstrip() + (
                "\n\nColorDefinition#org-eclipse-ui-workbench-ACTIVE_NOFOCUS_TAB_BG_%s {\n"
                "\tcolor: %s;\n}\n") % (end, active)
    css = re.sub(r"\n{3,}", "\n\n", css).rstrip() + "\n\n"
    return css + table_border_block(css) + CLASSIC_TABS


shutil.rmtree("themes/classic", ignore_errors=True)
names = sorted(d for d in os.listdir("themes") if os.path.isfile("themes/%s/%s.css" % (d, d)))

for n in names:
    p = "themes/%s/%s.css" % (n, n)
    with open(p, encoding="utf-8", newline="") as f:
        t = f.read()
    with open(p, "w", encoding="utf-8", newline="") as f:
        f.write(process(t))

x = ['<?xml version="1.0" encoding="UTF-8"?>', '<?eclipse version="3.4"?>', "<plugin>"]
for n in names:
    x += [
        "   <extension",
        '         id="com.brito.theme.%s"' % n,
        '         name="%s Theme"' % n.capitalize(),
        '         point="org.eclipse.e4.ui.css.swt.theme">',
        "      <theme",
        '            basestylesheeturi="themes/%s/%s.css"' % (n, n),
        '            id="com.brito.theme.%s.theme"' % n,
        '            label="GUI - %s"' % n.capitalize(),
        '            os="win32">',
        "      </theme>",
        "   </extension>",
    ]
x += ["</plugin>", ""]
with open("plugin.xml", "w", encoding="utf-8", newline="\n") as f:
    f.write("\n".join(x))

subprocess.check_call([sys.executable, "build_site.py"])
print("Temas:", ", ".join(names))
