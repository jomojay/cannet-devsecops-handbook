"""Give an exported handbook DOCX a full-bleed A4 front cover (no margins, no border).

The doc's own Export puts the cover image inside the page margins, so it prints with a white
border. This script removes that in-page cover, adds the cover as a full-page image in its own
zero-margin first section, switches the body to A4 with 2 cm margins, and changes nothing else.

Usage:
  python tools/publish/fullbleed_cover.py exported.docx assets/cover/global/CanNet-Handbook-Global-Cover.png \
      CanNet-Handbook-Global-Edition.docx
  soffice --headless --convert-to pdf CanNet-Handbook-Global-Edition.docx    # print-ready PDF
Requires the `zip` command.
"""
import re, shutil, sys, zipfile, os
src, cover, out = sys.argv[1:4]
w = "tmp_" + os.path.basename(out)
shutil.rmtree(w, ignore_errors=True)
zipfile.ZipFile(src).extractall(w)
doc = open(f"{w}/word/document.xml", encoding="utf-8").read()
rels = open(f"{w}/word/_rels/document.xml.rels", encoding="utf-8").read()
ct = open(f"{w}/[Content_Types].xml", encoding="utf-8").read()

# 1. drop the in-doc cover (first paragraph holding a drawing) and the "Start here" tab title before it
body = doc.index("<w:body>") + len("<w:body>")
paras = re.finditer(r"<w:p>.*?</w:p>", doc[body:], re.S)
removed = 0
for m in paras:
    if "<w:drawing>" in m.group(0):
        end = body + m.end()
        doc = doc[:body] + doc[end:]
        removed = 1
        break
assert removed, "no cover drawing found"
doc = doc.replace('<w:body><w:p><w:pPr><w:pStyle w:val="Heading1"/></w:pPr><w:r><w:t xml:space="preserve">Start here</w:t></w:r></w:p>', "<w:body>", 1)

# 2. add the cover image part
shutil.copy(cover, f"{w}/word/media/fullbleed_cover.png")
rels = rels.replace("</Relationships>", '<Relationship Id="rIdFullBleedCover" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" Target="media/fullbleed_cover.png"/></Relationships>')
if 'Extension="png"' not in ct:
    ct = ct.replace("<Types ", "<Types ").replace("</Types>", '<Default Extension="png" ContentType="image/png"/></Types>')

A4W, A4H = 11906, 16838          # twentieths of a point
EW, EH = 7560310, 10692130        # EMU for 210 x 297 mm
cover_p = f'''<w:p><w:pPr><w:spacing w:before="0" w:after="0" w:line="20" w:lineRule="exact"/><w:sectPr><w:pgSz w:w="{A4W}" w:h="{A4H}"/><w:pgMar w:top="0" w:right="0" w:bottom="0" w:left="0" w:header="0" w:footer="0" w:gutter="0"/><w:titlePg/></w:sectPr></w:pPr><w:r><w:rPr><w:sz w:val="2"/></w:rPr><w:drawing><wp:anchor distT="0" distB="0" distL="0" distR="0" simplePos="0" relativeHeight="251659264" behindDoc="1" locked="1" layoutInCell="1" allowOverlap="1"><wp:simplePos x="0" y="0"/><wp:positionH relativeFrom="page"><wp:posOffset>0</wp:posOffset></wp:positionH><wp:positionV relativeFrom="page"><wp:posOffset>0</wp:posOffset></wp:positionV><wp:extent cx="{EW}" cy="{EH}"/><wp:effectExtent l="0" t="0" r="0" b="0"/><wp:wrapNone/><wp:docPr id="9001" name="Front cover" descr="Front cover"/><wp:cNvGraphicFramePr><a:graphicFrameLocks xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" noChangeAspect="1"/></wp:cNvGraphicFramePr><a:graphic xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"><a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/picture"><pic:pic xmlns:pic="http://schemas.openxmlformats.org/drawingml/2006/picture"><pic:nvPicPr><pic:cNvPr id="9001" name="Front cover"/><pic:cNvPicPr/></pic:nvPicPr><pic:blipFill><a:blip r:embed="rIdFullBleedCover"/><a:stretch><a:fillRect/></a:stretch></pic:blipFill><pic:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="{EW}" cy="{EH}"/></a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom></pic:spPr></pic:pic></a:graphicData></a:graphic></wp:anchor></w:drawing></w:r></w:p>'''
doc = doc.replace("<w:body>", "<w:body>" + cover_p, 1)

# 3. body section: A4, 2 cm margins
doc = re.sub(r'<w:pgSz w:w="12240" w:h="15840"/><w:pgMar[^>]*/>',
             f'<w:pgSz w:w="{A4W}" w:h="{A4H}"/><w:pgMar w:top="1134" w:right="1134" w:bottom="1134" w:left="1134" w:header="567" w:footer="567" w:gutter="0"/>', doc)
# shared namespaces needed by the anchor
if "xmlns:wp=" not in doc[:2000]:
    doc = doc.replace("<w:document ", '<w:document xmlns:wp="http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing" ', 1)
open(f"{w}/word/document.xml", "w", encoding="utf-8").write(doc)
open(f"{w}/word/_rels/document.xml.rels", "w", encoding="utf-8").write(rels)
open(f"{w}/[Content_Types].xml", "w", encoding="utf-8").write(ct)
if os.path.exists(out): os.remove(out)
os.system(f"cd {w} && zip -XrDqy ../{out} .")
shutil.rmtree(w)
print("ok", out)
