import json
from pathlib import Path
import sys
from urllib.parse import unquote
from zipfile import ZipFile, ZIP_DEFLATED
from xml.etree import ElementTree as ET

stage, destination = map(Path, sys.argv[1:])
draft = stage / 'geometry_draft.xlsx'
link_groups = json.loads((stage / 'links.json').read_text(encoding='utf8'))
S = 'http://schemas.openxmlformats.org/spreadsheetml/2006/main'
R = 'http://schemas.openxmlformats.org/officeDocument/2006/relationships'
P = 'http://schemas.openxmlformats.org/package/2006/relationships'
ET.register_namespace('', S)
ET.register_namespace('r', R)

with ZipFile(draft) as z:
    updates = {}
    for i in range(1, 5):
        filename = f'xl/worksheets/sheet{i}.xml'
        sheet = ET.fromstring(z.read(filename))
        view = sheet.find(f'{{{S}}}sheetViews/{{{S}}}sheetView')
        if i <= 3 and view is not None:
            for child in list(view):
                if child.tag in [f'{{{S}}}pane', f'{{{S}}}selection']:
                    view.remove(child)
            pane = ET.Element(f'{{{S}}}pane', {
                'xSplit':'3', 'ySplit':'6', 'topLeftCell':'D7',
                'activePane':'bottomRight', 'state':'frozen',
            })
            view.insert(0, pane)
        if str(i) in link_groups:
            relfile = f'xl/worksheets/_rels/sheet{i}.xml.rels'
            rels = (ET.fromstring(z.read(relfile)) if relfile in z.namelist()
                    else ET.Element(f'{{{P}}}Relationships'))
            used_ids = {rel.get('Id') for rel in rels}
            group = ET.Element(f'{{{S}}}hyperlinks')
            for n, (cell, target) in enumerate(link_groups[str(i)], 1):
                relid = f'rIdGeometryLink{n}'
                assert relid not in used_ids
                if not target.startswith('https://'):
                    assert (destination.parent / unquote(target)).is_file(), target
                ET.SubElement(group, f'{{{S}}}hyperlink', {'ref':cell, f'{{{R}}}id':relid})
                ET.SubElement(rels, f'{{{P}}}Relationship', {
                    'Id':relid, 'Type':R+'/hyperlink', 'Target':target, 'TargetMode':'External',
                })
            prior = {'sheetPr','dimension','sheetViews','sheetFormatPr','cols','sheetData',
                     'sheetCalcPr','sheetProtection','protectedRanges','scenarios','autoFilter',
                     'sortState','dataConsolidate','customSheetViews','mergeCells','phoneticPr',
                     'conditionalFormatting','dataValidations'}
            index = next((j for j,e in enumerate(sheet)
                          if e.tag.split('}',1)[-1] not in prior), len(sheet))
            sheet.insert(index,group)
            updates[relfile] = ET.tostring(rels, encoding='utf-8', xml_declaration=True)
        updates[filename] = ET.tostring(sheet, encoding='utf-8', xml_declaration=True)

    workbook = ET.fromstring(z.read('xl/workbook.xml'))
    calc = workbook.find(f'{{{S}}}calcPr')
    if calc is None:
        calc = ET.SubElement(workbook, f'{{{S}}}calcPr')
    calc.attrib.update(calcMode='autoNoTable', iterate='1', iterateCount='100', iterateDelta='0.001')
    updates['xl/workbook.xml'] = ET.tostring(workbook, encoding='utf-8', xml_declaration=True)
    with ZipFile(destination, 'x', ZIP_DEFLATED) as result:
        for filename in z.namelist():
            result.writestr(filename, updates.pop(filename) if filename in updates else z.read(filename))
        for filename, content in updates.items():
            result.writestr(filename, content)

with ZipFile(destination) as z:
    assert z.testzip() is None
    for i, expected in link_groups.items():
        sheet = ET.fromstring(z.read(f'xl/worksheets/sheet{i}.xml'))
        rels = ET.fromstring(z.read(f'xl/worksheets/_rels/sheet{i}.xml.rels'))
        by_id = {rel.get('Id'): rel.get('Target') for rel in rels}
        actual = [(row.get('ref'), by_id[row.get(f'{{{R}}}id')])
                  for row in sheet.findall(f'{{{S}}}hyperlinks/{{{S}}}hyperlink')]
        assert actual == [tuple(link) for link in expected]
    assert len(ET.fromstring(z.read('xl/worksheets/sheet1.xml')).findall(f'.//{{{S}}}sheetData/{{{S}}}row')) >= 182
print(destination)
print('Verified every saved hyperlink target and workbook ZIP integrity.')
