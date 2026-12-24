"""The presentation as a flat OpenDocument file: three plain slides."""
from pathlib import Path
from xml.sax.saxutils import escape
ink, soft, line, blue, green, sand = "#1f2a30", "#5d6b73", "#d5dbde", "#1f5f8b", "#2f7d5b", "#c98a1b"
styles, n = [], 0
def text(x, y, w, h, words, size, colour=ink, bold=False, align="start"):
    global n; n += 1
    styles.append(f'<style:style style:name="g{n}" style:family="graphic"><style:graphic-properties draw:stroke="none" draw:fill="none" fo:padding="0cm" draw:textarea-vertical-align="middle" draw:auto-grow-height="false" fo:wrap-option="wrap"/></style:style>'
                  f'<style:style style:name="p{n}" style:family="paragraph"><style:paragraph-properties fo:text-align="{align}"/></style:style>'
                  f'<style:style style:name="t{n}" style:family="text"><style:text-properties fo:font-family="Lato" fo:font-size="{size}pt" fo:color="{colour}" fo:font-weight="{"bold" if bold else "normal"}"/></style:style>')
    return f'<draw:frame draw:style-name="g{n}" svg:x="{x}cm" svg:y="{y}cm" svg:width="{w}cm" svg:height="{h}cm"><draw:text-box><text:p text:style-name="p{n}"><text:span text:style-name="t{n}">{escape(words)}</text:span></text:p></draw:text-box></draw:frame>'
def box(x, y, w, h, colour):
    global n; n += 1
    styles.append(f'<style:style style:name="g{n}" style:family="graphic"><style:graphic-properties draw:stroke="none" draw:fill="solid" draw:fill-color="{colour}"/></style:style>')
    return f'<draw:rect draw:style-name="g{n}" svg:x="{x}cm" svg:y="{y}cm" svg:width="{w}cm" svg:height="{h}cm"/>'
def head(title, number):
    return [box(0, 0, 28, 0.35, blue), text(1.8, 1.2, 24, 1.8, title, 32, ink, True), text(1.8, 14.5, 20, 0.7, "Weekly meeting, December 24, 2026", 11, soft), text(24.2, 14.5, 2, 0.7, str(number), 11, soft, align="end")]
one = [box(0, 0, 0.9, 15.75, blue), text(3, 4.6, 23, 2.6, "Release 2.4", 54, ink, True), text(3, 7.3, 23, 1.4, "What is left, and who does it", 26, soft), text(3, 13.2, 20, 0.9, "Weekly meeting, December 24, 2026", 14, soft)]
two = head("What is left", 2)
for i, (what, how, colour) in enumerate((("German translation", "82% done", sand), ("Installer for Windows", "being tested", sand), ("Crash when printing", "fixed, needs a review", green))):
    y = 4.2 + i * 2.9
    two += [box(1.8, y, 24.4, 0.04, line), box(1.8, y + 1.05, 0.55, 0.55, colour), text(3.1, y + 0.45, 12, 1.8, what, 24), text(16, y + 0.45, 10.2, 1.8, how, 24, soft)]
three = head("Schedule", 3)
left, day = 9.2, 1.45
days = [4, 5, 6, 7, 8, 11, 12, 13, 14]  # working days in January 2027
at = {d: left + i * (day + 0.4) for i, d in enumerate(days)}
for d in days:
    three.append(text(at[d] - 0.3, 4, day + 0.9, 1, f"Jan {d}", 13, soft, align="center"))
three.append(box(1.8, 5.1, 24.4, 0.04, line))
for i, (what, a, b, colour) in enumerate((("Testing", 4, 8, blue), ("German translation", 4, 11, sand), ("Announcement", 11, 12, soft), ("Release", 14, 14, green))):
    y = 5.6 + i * 2.05
    three += [text(1.8, y, 7.2, 1.3, what, 20), box(at[a], y + 0.2, at[b] - at[a] + day + 0.3, 0.95, colour), box(1.8, y + 1.65, 24.4, 0.02, line)]
pages = "".join(f'<draw:page draw:name="s{i}" draw:style-name="dp" draw:master-page-name="Default">{"".join(p)}</draw:page>' for i, p in enumerate((one, two, three), 1))
ns = " ".join(f'xmlns:{k}="urn:oasis:names:tc:opendocument:xmlns:{v}:1.0"' for k, v in dict(office="office", style="style", text="text", draw="drawing", fo="xsl-fo-compatible", svg="svg-compatible", presentation="presentation").items())
show = Path(__file__).with_name("show")
show.mkdir(exist_ok=True)
show.joinpath("Release 2.4.fodp").write_text(f'''<?xml version="1.0" encoding="UTF-8"?>
<office:document {ns} office:version="1.2" office:mimetype="application/vnd.oasis.opendocument.presentation"><office:automatic-styles>
<style:page-layout style:name="PM"><style:page-layout-properties fo:margin="0cm" fo:page-width="28cm" fo:page-height="15.75cm" style:print-orientation="landscape"/></style:page-layout>
<style:style style:name="dp" style:family="drawing-page"><style:drawing-page-properties draw:fill="solid" draw:fill-color="#ffffff" presentation:transition-type="manual"/></style:style>{"".join(styles)}</office:automatic-styles>
<office:master-styles><style:master-page style:name="Default" style:page-layout-name="PM" draw:style-name="dp"/></office:master-styles>
<office:body><office:presentation>{pages}<presentation:settings presentation:mouse-visible="false"/></office:presentation></office:body></office:document>''')
