"""Write an InDesign IDML package from a kit format.

Layers: Text, Graphics, Images, Labels (non-printing placeholder labels).
Master page A holds margins, 12 columns and row guides.
Paragraph styles are named after the kit's type scale.
"""
import os
import sys
import zipfile
from xml.sax.saxutils import escape, quoteattr

from layouts import COLOURS, WEIGHTS, KIT_NAME, all_formats, extra_formats

PT = 72 / 25.4
DOM = "8.0"
NS = 'xmlns:idPkg="http://ns.adobe.com/AdobeInDesign/idml/1.0/packaging"'
HDR = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'

LAYERS = [("lyText", "Text", True), ("lyGraphics", "Graphics", True),
          ("lyImages", "Images", True), ("lyLabels", "Placeholder labels (do not print)", False)]


def f(v):
    return f"{v:.3f}".rstrip("0").rstrip(".")


def colour_xml():
    out = [
        '<Color Self="Color/Black" Model="Process" Space="CMYK" ColorValue="0 0 0 100" '
        'ColorOverride="Specialblack" AlternateSpace="NoAlternateColor" AlternateColorValue="" '
        'Name="Black" ColorEditable="false" ColorRemovable="false" Visible="true" SwatchCreatorID="7937"/>',
        '<Color Self="Color/Paper" Model="Process" Space="CMYK" ColorValue="0 0 0 0" '
        'ColorOverride="Specialpaper" AlternateSpace="NoAlternateColor" AlternateColorValue="" '
        'Name="Paper" ColorEditable="true" ColorRemovable="false" Visible="true" SwatchCreatorID="7937"/>',
        '<Color Self="Color/Registration" Model="Registration" Space="CMYK" ColorValue="100 100 100 100" '
        'ColorOverride="Specialregistration" AlternateSpace="NoAlternateColor" AlternateColorValue="" '
        'Name="Registration" ColorEditable="false" ColorRemovable="false" Visible="true" SwatchCreatorID="7937"/>',
    ]
    names = {"ink": "Ink", "grey": "Grey", "accent": "Accent", "ph": "Placeholder",
             "phline": "Placeholder line"}
    for k, n in names.items():
        r, g, b = COLOURS[k]
        out.append(f'<Color Self="Color/{n}" Model="Process" Space="RGB" ColorValue="{r} {g} {b}" '
                   f'ColorOverride="Normal" AlternateSpace="NoAlternateColor" AlternateColorValue="" '
                   f'Name="{n}" ColorEditable="true" ColorRemovable="true" Visible="true" '
                   f'SwatchCreatorID="7937"/>')
    out.append('<Swatch Self="Swatch/None" Name="None" ColorEditable="false" ColorRemovable="false" '
               'Visible="true" SwatchCreatorID="7937"/>')
    out.append('<StrokeStyle Self="StrokeStyle/$ID/Solid" Name="$ID/Solid"/>')
    return names, f'{HDR}<idPkg:Graphic {NS} DOMVersion="{DOM}">\n' + "\n".join(out) + "\n</idPkg:Graphic>"


CNAMES = {"ink": "Ink", "grey": "Grey", "accent": "Accent", "ph": "Placeholder", "phline": "Placeholder line"}


def fonts_xml():
    fonts = []
    for w in WEIGHTS:
        full = f"Inter {w}"
        fonts.append(f'<Font Self="diInter{w}" FontFamily="Inter" Name="{full}" PostScriptName="Inter-{w}" '
                     f'Status="NotAvailable" FontStyleName="{w}" FontType="TrueType" WritingScript="0" '
                     f'FullName="{full}" FullNameNative="{full}" FontStyleNameNative="{w}" '
                     f'PlatformName="$ID/" Version="Version 4.001"/>')
    return (f'{HDR}<idPkg:Fonts {NS} DOMVersion="{DOM}">\n<FontFamily Self="diInter" Name="Inter">\n'
            + "\n".join(fonts) + "\n</FontFamily>\n</idPkg:Fonts>")


def styles_xml(styles):
    ps = ['<ParagraphStyle Self="ParagraphStyle/$ID/[No paragraph style]" Name="$ID/[No paragraph style]" '
          'Imported="false" FillColor="Color/Black" FontStyle="Regular" PointSize="12" Hyphenation="true">'
          '<Properties><AppliedFont type="string">Inter</AppliedFont><Leading type="enumeration">Auto</Leading>'
          '</Properties></ParagraphStyle>',
          '<ParagraphStyle Self="ParagraphStyle/$ID/NormalParagraphStyle" Name="$ID/NormalParagraphStyle" '
          'Imported="false" NextStyle="ParagraphStyle/$ID/NormalParagraphStyle" KeyboardShortcut="0 0">'
          '<Properties><BasedOn type="string">$ID/[No paragraph style]</BasedOn></Properties></ParagraphStyle>']
    for name, s in styles.items():
        caps = ' Capitalization="AllCaps"' if s["caps"] else ""
        ps.append(
            f'<ParagraphStyle Self="ParagraphStyle/{name}" Name="{name}" Imported="false" '
            f'NextStyle="ParagraphStyle/{name}" KeyboardShortcut="0 0" FillColor="Color/{CNAMES[s["colour"]]}" '
            f'FontStyle="{s["weight"]}" PointSize="{f(s["size"])}" Tracking="{s["tracking"]}" '
            f'SpaceAfter="{f(s["after"])}" Hyphenation="false"{caps}>'
            f'<Properties><BasedOn type="string">$ID/[No paragraph style]</BasedOn>'
            f'<AppliedFont type="string">Inter</AppliedFont>'
            f'<Leading type="unit">{f(s["leading"])}</Leading></Properties></ParagraphStyle>')
    return (f'{HDR}<idPkg:Styles {NS} DOMVersion="{DOM}">\n'
            '<RootCharacterStyleGroup Self="rcsg"><CharacterStyle Self="CharacterStyle/$ID/[No character style]" '
            'Imported="false" Name="$ID/[No character style]"/></RootCharacterStyleGroup>\n'
            '<RootParagraphStyleGroup Self="rpsg">\n' + "\n".join(ps) + '\n</RootParagraphStyleGroup>\n'
            '<RootCellStyleGroup Self="rcellsg"><CellStyle Self="CellStyle/$ID/[None]" Name="$ID/[None]"/>'
            '</RootCellStyleGroup>\n'
            '<RootTableStyleGroup Self="rtsg"><TableStyle Self="TableStyle/$ID/[No table style]" '
            'Name="$ID/[No table style]"/><TableStyle Self="TableStyle/$ID/[Basic Table]" '
            'Name="$ID/[Basic Table]"/></RootTableStyleGroup>\n'
            '<RootObjectStyleGroup Self="rosg">'
            '<ObjectStyle Self="ObjectStyle/$ID/[None]" Name="$ID/[None]"/>'
            '<ObjectStyle Self="ObjectStyle/$ID/[Normal Graphics Frame]" Name="$ID/[Normal Graphics Frame]"/>'
            '<ObjectStyle Self="ObjectStyle/$ID/[Normal Text Frame]" Name="$ID/[Normal Text Frame]"/>'
            '<ObjectStyle Self="ObjectStyle/$ID/[Normal Grid]" Name="$ID/[Normal Grid]"/>'
            '</RootObjectStyleGroup>\n'
            '</idPkg:Styles>')


def prefs_xml(fmt):
    g = fmt["grid"]
    body = fmt["styles"]["Body"]["leading"]
    return (f'{HDR}<idPkg:Preferences {NS} DOMVersion="{DOM}">\n'
            f'<DocumentPreference PageHeight="{f(fmt["H"] * PT)}" PageWidth="{f(fmt["W"] * PT)}" '
            f'PagesPerDocument="{len(fmt["pages"])}" FacingPages="false" DocumentBleedTopOffset="0" '
            f'DocumentBleedBottomOffset="0" DocumentBleedInsideOrLeftOffset="0" '
            f'DocumentBleedOutsideOrRightOffset="0" DocumentBleedUniformSize="true" '
            f'PageBinding="LeftToRight" ColumnDirection="Horizontal" Intent="PrintIntent"/>\n'
            f'<MarginPreference ColumnCount="{g.cols}" ColumnGutter="{f(g.g * PT)}" Top="{f(g.t * PT)}" '
            f'Bottom="{f(g.b * PT)}" Left="{f(g.l * PT)}" Right="{f(g.r * PT)}" ColumnDirection="Horizontal"/>\n'
            f'<GridPreference DocumentGridShown="false" DocumentGridSnapto="false" BaselineGridShown="false" '
            f'BaselineStart="{f(g.t * PT)}" BaselineDivision="{f(body)}" BaselineGridRelativeOption="TopOfPageOfBaselineGridRelativeOption"/>\n'
            f'<ViewPreference HorizontalMeasurementUnits="Millimeters" VerticalMeasurementUnits="Millimeters" '
            f'ShowFrameEdges="true" ShowRulers="true"/>\n'
            f'</idPkg:Preferences>')


def path_geom(x, y, w, h):
    """Rectangle in spread coordinates (points). Page top-left = (0, -H/2)."""
    pts = [(x, y), (x, y + h), (x + w, y + h), (x + w, y)]
    pp = "".join(f'<PathPointType Anchor="{f(a)} {f(b)}" LeftDirection="{f(a)} {f(b)}" '
                 f'RightDirection="{f(a)} {f(b)}"/>' for a, b in pts)
    return (f'<Properties><PathGeometry><GeometryPathType PathOpen="false"><PathPointArray>{pp}'
            f'</PathPointArray></GeometryPathType></PathGeometry></Properties>')


class Builder:
    def __init__(self, fmt):
        self.fmt = fmt
        self.n = 0
        self.stories = {}

    def uid(self, p):
        self.n += 1
        return f"{p}{self.n}"

    def to_spread(self, el):
        Hpt = self.fmt["H"] * PT
        return el["x"] * PT, el["y"] * PT - Hpt / 2, el["w"] * PT, el["h"] * PT

    def story(self, paras, align=None):
        sid = self.uid("st")
        rng = []
        just = ' Justification="RightAlign"' if align == "right" else ""
        for i, (sname, raw) in enumerate(paras):
            content = escape(raw).replace("\n", " ")
            br = "<Br/>" if i < len(paras) - 1 else ""
            rng.append(f'<ParagraphStyleRange AppliedParagraphStyle="ParagraphStyle/{sname}"{just}>'
                       f'<CharacterStyleRange AppliedCharacterStyle="CharacterStyle/$ID/[No character style]">'
                       f'<Content>{content}</Content>{br}</CharacterStyleRange></ParagraphStyleRange>')
        self.stories[sid] = (f'{HDR}<idPkg:Story {NS} DOMVersion="{DOM}">\n'
                             f'<Story Self="{sid}" AppliedTOCStyle="n" TrackChanges="false" StoryTitle="$ID/" '
                             f'AppliedNamedGrid="n"><StoryPreference OpticalMarginAlignment="false" '
                             f'OpticalMarginSize="12" FrameType="TextFrameType" StoryOrientation="Horizontal" '
                             f'StoryDirection="LeftToRightDirection"/>' + "".join(rng) +
                             '</Story>\n</idPkg:Story>')
        return sid

    def text_frame(self, el, layer="lyText", name=None):
        sid = self.story(el["paras"], el.get("align"))
        x, y, w, h = self.to_spread(el)
        nm = f' Name={quoteattr(name)}' if name else ""
        return (f'<TextFrame Self="{self.uid("tf")}" ParentStory="{sid}" PreviousTextFrame="n" '
                f'NextTextFrame="n" ContentType="TextType" ItemLayer="{layer}"{nm} '
                f'AppliedObjectStyle="ObjectStyle/$ID/[Normal Text Frame]" FillColor="Swatch/None" '
                f'StrokeColor="Swatch/None" StrokeWeight="0" ItemTransform="1 0 0 1 0 0">'
                f'{path_geom(x, y, w, h)}'
                f'<TextFramePreference TextColumnCount="1" AutoSizingType="Off" '
                f'VerticalJustification="TopAlign" FirstBaselineOffset="AscentOffset"/>'
                f'</TextFrame>')

    def rect(self, el, fill, layer, name, graphic=True):
        x, y, w, h = self.to_spread(el)
        ct = "GraphicType" if graphic else "Unassigned"
        return (f'<Rectangle Self="{self.uid("rc")}" ContentType="{ct}" ItemLayer="{layer}" '
                f'Name={quoteattr(name)} FillColor="Color/{fill}" StrokeColor="Swatch/None" StrokeWeight="0" '
                f'AppliedObjectStyle="ObjectStyle/$ID/[Normal Graphics Frame]" ItemTransform="1 0 0 1 0 0">'
                f'{path_geom(x, y, w, h)}</Rectangle>')

    def placeholder_label(self, el):
        st = self.fmt["styles"]["Placeholder"]
        lh = st["leading"] / PT * 1.6
        lab = dict(kind="text", x=el["x"], y=el["y"] + el["h"] / 2 - lh / 2, w=el["w"], h=lh,
                   paras=[("Placeholder", el["label"])])
        sid = self.story(lab["paras"])
        # centre the label
        self.stories[sid] = self.stories[sid].replace(
            'AppliedParagraphStyle="ParagraphStyle/Placeholder"',
            'AppliedParagraphStyle="ParagraphStyle/Placeholder" Justification="CenterAlign"')
        x, y, w, h = self.to_spread(lab)
        return (f'<TextFrame Self="{self.uid("tf")}" ParentStory="{sid}" PreviousTextFrame="n" '
                f'NextTextFrame="n" ContentType="TextType" ItemLayer="lyLabels" '
                f'AppliedObjectStyle="ObjectStyle/$ID/[Normal Text Frame]" FillColor="Swatch/None" '
                f'StrokeColor="Swatch/None" StrokeWeight="0" ItemTransform="1 0 0 1 0 0">'
                f'{path_geom(x, y, w, h)}'
                f'<TextFramePreference TextColumnCount="1" AutoSizingType="Off" '
                f'VerticalJustification="CenterAlign" FirstBaselineOffset="AscentOffset"/></TextFrame>')

    def page_xml(self, self_id, name, master, extra=""):
        g = self.fmt["grid"]
        W, H = self.fmt["W"] * PT, self.fmt["H"] * PT
        am = f'AppliedMaster="{master}"' if master else 'AppliedMaster="n"'
        return (f'<Page Self="{self_id}" Name="{name}" {am} OverrideList="" TabOrder="" '
                f'GridStartingPoint="TopOutside" UseMasterGrid="true" '
                f'GeometricBounds="0 0 {f(H)} {f(W)}" ItemTransform="1 0 0 1 0 {f(-H / 2)}" '
                f'MasterPageTransform="1 0 0 1 0 0">'
                f'<Properties><PageColor type="enumeration">UseMasterColor</PageColor></Properties>'
                f'<MarginPreference ColumnCount="{g.cols}" ColumnGutter="{f(g.g * PT)}" Top="{f(g.t * PT)}" '
                f'Bottom="{f(g.b * PT)}" Left="{f(g.l * PT)}" Right="{f(g.r * PT)}" '
                f'ColumnDirection="Horizontal" ColumnsPositions="{self.colpos()}"/>{extra}</Page>')

    def colpos(self):
        g = self.fmt["grid"]
        pos = []
        for i in range(g.cols):
            a = (g.x(i) - g.l) * PT
            pos += [a, a + g.cw * PT]
        return " ".join(f(p) for p in pos)

    def build(self, path):
        fmt = self.fmt
        g = fmt["grid"]
        W, H = fmt["W"] * PT, fmt["H"] * PT
        files = {}
        # master with row guides
        guides = []
        for r in range(g.rows):
            for yy in (g.y(r), g.y(r) + g.rh):
                if r == 0 and yy == g.y(0):
                    continue
                if r == g.rows - 1 and yy == g.y(r) + g.rh:
                    continue
                guides.append(f'<Guide Self="{self.uid("gd")}" OrientationType="Horizontal" '
                              f'Location="{f(yy * PT)}" FitToPage="false" ViewThreshold="5" Locked="false" '
                              f'ItemLayer="lyText" PageIndex="0" GuideType="Ruler" GuideColor="Cyan"/>')
        master = (f'{HDR}<idPkg:MasterSpread {NS} DOMVersion="{DOM}">\n'
                  f'<MasterSpread Self="msA" Name="A-Grid" NamePrefix="A" BaseName="Grid" '
                  f'ShowMasterItems="true" PageCount="1" OverriddenPageItemProps="" PrimaryTextFrame="n" '
                  f'ItemTransform="1 0 0 1 0 0">'
                  + self.page_xml("mpA", "A", None, "".join(guides)).replace(
                      'GridStartingPoint="TopOutside" UseMasterGrid="true" ', "")
                  + '</MasterSpread>\n</idPkg:MasterSpread>')
        files["MasterSpreads/MasterSpread_msA.xml"] = master

        spread_ids = []
        page_ids = []
        for i, page in enumerate(fmt["pages"]):
            items = []
            for el in page["elements"]:
                if el["kind"] == "img":
                    items.append(self.rect(el, "Placeholder", "lyImages", "Image: " + el["label"]))
                    items.append(self.placeholder_label(el))
                elif el["kind"] == "bar":
                    items.append(self.rect(el, CNAMES[el["colour"]], "lyGraphics", "Bar", graphic=False))
                elif el["kind"] == "text":
                    items.append(self.text_frame(el))
            sp = f"sp{i + 1}"
            pg = f"pg{i + 1}"
            spread_ids.append(sp)
            page_ids.append(pg)
            files[f"Spreads/Spread_{sp}.xml"] = (
                f'{HDR}<idPkg:Spread {NS} DOMVersion="{DOM}">\n'
                f'<Spread Self="{sp}" PageCount="1" BindingLocation="0" AllowPageShuffle="true" '
                f'ShowMasterItems="true" FlattenerOverride="Default" '
                f'ItemTransform="1 0 0 1 0 {f(i * (H + 36))}">'
                + self.page_xml(pg, str(i + 1), "msA") + "".join(items) +
                '</Spread>\n</idPkg:Spread>')

        names, graphic = colour_xml()
        files["Resources/Graphic.xml"] = graphic
        files["Resources/Fonts.xml"] = fonts_xml()
        files["Resources/Styles.xml"] = styles_xml(fmt["styles"])
        files["Resources/Preferences.xml"] = prefs_xml(fmt)
        for sid, xml in self.stories.items():
            files[f"Stories/Story_{sid}.xml"] = xml
        files["XML/BackingStory.xml"] = (
            f'{HDR}<idPkg:BackingStory {NS} DOMVersion="{DOM}">\n'
            '<XmlStory Self="bs" AppliedTOCStyle="n" TrackChanges="false" StoryTitle="$ID/" '
            'AppliedNamedGrid="n"><ParagraphStyleRange AppliedParagraphStyle="ParagraphStyle/$ID/NormalParagraphStyle">'
            '<CharacterStyleRange AppliedCharacterStyle="CharacterStyle/$ID/[No character style]"/>'
            '</ParagraphStyleRange></XmlStory>\n</idPkg:BackingStory>')
        files["META-INF/container.xml"] = (
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
            '<container version="1.0" xmlns="urn:oasis:names:tc:opendocument:xmlns:container">'
            '<rootfiles><rootfile full-path="designmap.xml" media-type="text/xml"/></rootfiles></container>')

        layers = "".join(
            f'<Layer Self="{lid}" Name={quoteattr(n)} Visible="true" Locked="false" IgnoreWrap="false" '
            f'ShowGuides="true" LockGuides="false" UI="true" Expendable="true" Printable="{str(p).lower()}">'
            f'<Properties><LayerColor type="enumeration">LightBlue</LayerColor></Properties></Layer>'
            for lid, n, p in LAYERS)
        dm = (f'{HDR}<?aid style="50" type="document" readerVersion="6.0" featureSet="257" product="8.0(370)" ?>\n'
              f'<Document {NS} DOMVersion="{DOM}" Self="d" StoryList="{" ".join(self.stories)}" '
              f'ZeroPoint="0 0" ActiveLayer="lyText">\n'
              '<idPkg:Graphic src="Resources/Graphic.xml"/>\n'
              '<idPkg:Fonts src="Resources/Fonts.xml"/>\n'
              '<idPkg:Styles src="Resources/Styles.xml"/>\n'
              '<idPkg:Preferences src="Resources/Preferences.xml"/>\n'
              f'{layers}\n'
              '<idPkg:MasterSpread src="MasterSpreads/MasterSpread_msA.xml"/>\n'
              + "".join(f'<idPkg:Spread src="Spreads/Spread_{s}.xml"/>\n' for s in spread_ids)
              + f'<Section Self="sec1" Length="{len(page_ids)}" Name="" ContinueNumbering="true" '
                f'IncludeSectionPrefix="false" PageNumberStyle="Arabic" PageStart="{page_ids[0]}" '
                f'SectionPrefix="" Marker=""/>\n'
              + '<idPkg:BackingStory src="XML/BackingStory.xml"/>\n'
              + "".join(f'<idPkg:Story src="Stories/Story_{s}.xml"/>\n' for s in self.stories)
              + '</Document>')
        files["designmap.xml"] = dm

        with zipfile.ZipFile(path, "w") as z:
            z.writestr(zipfile.ZipInfo("mimetype"), "application/vnd.adobe.indesign-idml-package",
                       compress_type=zipfile.ZIP_STORED)
            for name, data in files.items():
                z.writestr(name, data.encode("utf-8"), compress_type=zipfile.ZIP_DEFLATED)


if __name__ == "__main__":
    out = sys.argv[1]
    for fmt in all_formats() + extra_formats():
        d = os.path.join(out, fmt["id"])
        os.makedirs(d, exist_ok=True)
        Builder(fmt).build(os.path.join(d, f"{fmt['id']}-template.idml"))
    print("ok")
