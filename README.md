# GUI Themes para Eclipse / ABAP Development Tools

Temas de cor para o Eclipse (baseados no tema Default, com abas no estilo Classic):
GUI - Aqua, Gold, Ivory, Lavender, Mint, Orchid, Peach, Rose, Sage, Sand, Sky e Slate.

## Instalacao

1. No Eclipse: **Help > Install New Software... > Add...**
2. Em *Location*, informe: `https://alex-brito-91.github.io/eclipse-themes/`
3. Marque a categoria **brito**, avance e aceite a licenca.
4. Reinicie o Eclipse.
5. **Window > Preferences > General > Appearance > Theme** e escolha um dos temas `GUI - ...`.

Se o tema nao aparecer, inicie o Eclipse uma vez com o parametro `-clean`.

## Estrutura

| Pasta | Conteudo |
|---|---|
| `adt-themes/` | Fontes do plugin (`plugin.xml`, `themes/<cor>/<cor>.css`, `feature.xml`) |
| `docs/` | Update site publicado pelo GitHub Pages (gerado, nao editar) |

## Desenvolvimento

Dentro de `adt-themes/`:

```
python gen_default.py   # normaliza os CSS, gera plugin.xml e reconstroi o site
python build_site.py    # so reconstroi o jar e copia o site para ../docs
python publish_p2.py    # gera content.jar/artifacts.jar em ../docs (usa o Eclipse instalado)
```

Sempre rode `publish_p2.py` por ultimo: os metadados guardam a soma de verificacao dos jars.

## Nova versao

Para o Eclipse oferecer atualizacao, aumente a versao (ex.: `1.0.1`) em
`feature.xml`, `META-INF/MANIFEST.MF`, `site.xml` e `ID, VER` do `build_site.py`
(inclusive os nomes dos jars em `site.xml`), rode `python gen_default.py` e `python publish_p2.py`,
faca commit e push. Tambem ajuste `VERSION` no `publish_p2.py`.

## Publicacao (GitHub Pages)

Settings > Pages > Source: *Deploy from a branch* > Branch `main`, pasta `/docs`.

## Licenca

MIT. Veja o arquivo [LICENSE](LICENSE).
