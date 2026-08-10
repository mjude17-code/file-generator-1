from docx import Document
from docx.shared import Pt
from docx.enum.text import WD_PARAGRAPH_ALIGNMENT

doc = Document()
p = doc.add_paragraph()
p.alignment = WD_PARAGRAPH_ALIGNMENT.CENTER
r = p.add_run("Test Title")
r.font.name = "Georgia"
r.font.size = Pt(20)
r.font.bold = True

doc.save("output.docx")
print("Created: output.docx")
