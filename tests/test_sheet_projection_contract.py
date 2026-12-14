"""Contract test: converter output against the sheet-projection schema, synthetic data only."""
import copy
import json
import sys
import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile

from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tests/pilots/normative-r17"))
from convert_xlsx import convert

SCHEMA = json.loads((ROOT / "templates/normative-r17/sheet-projection.schema.json").read_bytes())
MAIN = 'xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"'
REL = 'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"'
PARTS = {
    "xl/workbook.xml": f'<workbook {MAIN} {REL}><sheets><sheet name="Fontes" sheetId="1" r:id="rId1"/>'
                       '<sheet name="Vazia" sheetId="2" state="hidden" r:id="rId2"/></sheets></workbook>',
    "xl/_rels/workbook.xml.rels": '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
                                  '<Relationship Id="rId1" Target="worksheets/sheet1.xml"/>'
                                  '<Relationship Id="rId2" Target="/xl/worksheets/sheet2.xml"/></Relationships>',
    "xl/sharedStrings.xml": f"<sst {MAIN}><si><t>id</t></si></sst>",
    "xl/worksheets/sheet1.xml": f'<worksheet {MAIN}><dimension ref="A1:F2"/><sheetData>'
                                '<row r="1"><c r="A1" t="s" s="1"><v>0</v></c></row>'
                                '<row r="2"><c r="A2"><v>7</v></c><c r="B2" t="b"><v>1</v></c>'
                                '<c r="C2" t="inlineStr"><is><t>texto</t></is></c>'
                                '<c r="D2"><f>A2*2</f><v>14</v></c>'
                                '<c r="E2" t="str"><f t="shared" si="0"/><v>x</v></c><c r="F2" s="2"/></row>'
                                "</sheetData></worksheet>",
    "xl/worksheets/sheet2.xml": f"<worksheet {MAIN}><sheetData/></worksheet>",
}


class SheetProjectionContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with tempfile.TemporaryDirectory() as tmp:
            book = Path(tmp) / "sintetica.xlsx"
            with ZipFile(book, "w") as z:
                for name, body in PARTS.items():
                    z.writestr(name, body)
            manifest = convert(book, Path(tmp) / "out")
            cls.docs = [json.loads((Path(tmp) / "out" / s["json"]).read_bytes()) for s in manifest["sheets"]]
        cls.validator = Draft202012Validator(SCHEMA)

    def test_schema_is_valid(self):
        Draft202012Validator.check_schema(SCHEMA)

    def test_converter_output_conforms(self):
        self.assertEqual(len(self.docs), 2)
        for doc in self.docs:
            with self.subTest(sheet=doc["sheet"]):
                self.assertEqual([e.message for e in self.validator.iter_errors(doc)], [])
        cells = self.docs[0]["rows"][1]["cells"]
        self.assertEqual([cells[a]["value"] for a in ("A2", "B2", "C2", "F2")], ["7", True, "texto", None])
        self.assertEqual(cells["D2"]["formula"], "A2*2")
        self.assertEqual((self.docs[1]["sheet_state"], self.docs[1]["dimension"]), ("hidden", None))

    def test_rejects_broken_projections(self):
        def cell(doc):
            return doc["rows"][0]["cells"]["A1"]
        mutations = {
            "missing_hash": lambda d: d.pop("source_sha256"),
            "short_hash": lambda d: d.update(source_sha256="abc"),
            "extra_field": lambda d: d.update(approved=True),
            "row_zero": lambda d: d["rows"][0].update(row=0),
            "bad_address": lambda d: d["rows"][0]["cells"].update({"1A": {"type": "n", "value": "1"}}),
            "numeric_value": lambda d: cell(d).update(value=1),
            "missing_type": lambda d: cell(d).pop("type"),
            "extra_cell_field": lambda d: cell(d).update(note="x"),
        }
        for name, mutate in mutations.items():
            doc = copy.deepcopy(self.docs[0])
            mutate(doc)
            with self.subTest(mutation=name):
                self.assertFalse(self.validator.is_valid(doc))


if __name__ == "__main__":
    unittest.main()
