import os
from docx import Document
from docx.shared import Pt, RGBColor, Inches
from docx.enum.text import WD_PARAGRAPH_ALIGNMENT
from docx.oxml.ns import qn
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from pptx import Presentation
from pptx.util import Inches as PptxInches, Pt as PptxPt
from pptx.enum.text import PP_ALIGN
from pptx.dml.color import RGBColor as PptxRGBColor

BASE_FONT = "Calibri"
HEAD_FONT = "Georgia"
PRIMARY_COLOR = RGBColor(0, 51, 102)
SECONDARY_COLOR = RGBColor(102, 102, 102)
ACCENT_COLOR = RGBColor(0, 102, 204)

def _desktop_path(filename):
    desktop = os.path.expanduser("~/Desktop")
    os.makedirs(desktop, exist_ok=True)
    safe_name = filename.replace("/", "_").replace("\\", "_").strip()
    return os.path.join(desktop, safe_name)

def make_docx(data):
    doc = Document()
    
    sections = doc.sections
    for section in sections:
        section.top_margin = Inches(1)
        section.bottom_margin = Inches(1)
        section.left_margin = Inches(1)
        section.right_margin = Inches(1)
    
    title = data.get("title", "Document")
    sections_data = data.get("sections", [])
    tables = data.get("tables", [])

    p = doc.add_paragraph()
    p.alignment = WD_PARAGRAPH_ALIGNMENT.CENTER
    r = p.add_run(title)
    r.font.name = HEAD_FONT
    r.font.size = Pt(24)
    r.font.bold = True
    r.font.color.rgb = PRIMARY_COLOR
    
    p_space = doc.add_paragraph()
    p_space.paragraph_format.space_after = Pt(12)

    for s in sections_data:
        h = doc.add_paragraph()
        h.paragraph_format.space_before = Pt(12)
        h.paragraph_format.space_after = Pt(6)
        r = h.add_run(s.get("heading", ""))
        r.font.name = HEAD_FONT
        r.font.size = Pt(16)
        r.font.bold = True
        r.font.color.rgb = PRIMARY_COLOR
        
        body_text = s.get("body", "")
        for line in body_text.splitlines():
            p = doc.add_paragraph(line)
            p.paragraph_format.space_after = Pt(6)
            p.paragraph_format.line_spacing = 1.15
            if p.runs:
                for run in p.runs:
                    run.font.name = BASE_FONT
                    run.font.size = Pt(11)
                    run.font.color.rgb = SECONDARY_COLOR

    for t in tables:
        csv = t.get("csv", "")
        if not csv.strip():
            continue
        rows = [row.split(",") for row in csv.strip().splitlines()]
        table = doc.add_table(rows=len(rows), cols=len(rows[0]))
        table.style = 'Light Grid Accent 1'
        
        for i, row in enumerate(rows):
            for j, cell_text in enumerate(row):
                table.rows[i].cells[j].text = cell_text.strip()
                for para in table.rows[i].cells[j].paragraphs:
                    for run in para.runs:
                        run.font.name = BASE_FONT
                        run.font.size = Pt(10)
                        if i == 0:
                            run.font.bold = True
                            run.font.color.rgb = RGBColor(255, 255, 255)

    doc.save(os.path.expanduser("~/Desktop") + "/" + data.get("title", "doc").replace(" ", "_") + ".docx")
    return doc

def make_pptx(data):
    prs = Presentation()
    prs.slide_width = PptxInches(10)
    prs.slide_height = PptxInches(7.5)
    
    title = data.get("title", "Presentation")
    sections_data = data.get("sections", [])

    blank_layout = prs.slide_layouts[6]
    
    slide = prs.slides.add_slide(blank_layout)
    background = slide.background
    fill = background.fill
    fill.solid()
    fill.fore_color.rgb = PptxRGBColor(255, 255, 255)
    
    title_box = slide.shapes.add_textbox(PptxInches(0.5), PptxInches(2.5), PptxInches(9), PptxInches(2))
    title_frame = title_box.text_frame
    title_frame.word_wrap = True
    p = title_frame.paragraphs[0]
    p.text = title
    p.font.name = HEAD_FONT
    p.font.size = PptxPt(54)
    p.font.bold = True
    p.font.color.rgb = PptxRGBColor(0, 51, 102)
    p.alignment = PP_ALIGN.CENTER

    for s in sections_data:
        slide = prs.slides.add_slide(prs.slide_layouts[6])
        background = slide.background
        fill = background.fill
        fill.solid()
        fill.fore_color.rgb = PptxRGBColor(255, 255, 255)
        
        heading_box = slide.shapes.add_textbox(PptxInches(0.5), PptxInches(0.5), PptxInches(9), PptxInches(1))
        heading_frame = heading_box.text_frame
        p = heading_frame.paragraphs[0]
        p.text = s.get("heading", "")
        p.font.name = HEAD_FONT
        p.font.size = PptxPt(40)
        p.font.bold = True
        p.font.color.rgb = PptxRGBColor(0, 51, 102)
        
        body_box = slide.shapes.add_textbox(PptxInches(1), PptxInches(1.8), PptxInches(8), PptxInches(5))
        body_frame = body_box.text_frame
        body_frame.word_wrap = True
        body_frame.clear()
        
        for line in s.get("body", "").splitlines():
            p = body_frame.add_paragraph()
            p.text = line
            p.font.name = BASE_FONT
            p.font.size = PptxPt(20)
            p.font.color.rgb = PptxRGBColor(102, 102, 102)
            p.level = 0
            p.space_before = PptxPt(6)

    prs.save(os.path.expanduser("~/Desktop") + "/" + data.get("title", "pres").replace(" ", "_") + ".pptx")
    return prs

def make_xlsx(data):
    wb = Workbook()
    ws = wb.active
    ws.title = data.get("title", "Sheet")[:31]
    tables = data.get("tables", [])

    header_fill = PatternFill(start_color="003366", end_color="003366", fill_type="solid")
    header_font = Font(bold=True, color="FFFFFF", name=BASE_FONT, size=11)
    body_font = Font(name=BASE_FONT, size=10)
    border = Border(
        left=Side(style='thin'),
        right=Side(style='thin'),
        top=Side(style='thin'),
        bottom=Side(style='thin')
    )
    center_align = Alignment(horizontal='center', vertical='center', wrap_text=True)

    row_num = 1
    for t in tables:
        csv = t.get("csv", "")
        if not csv.strip():
            continue
        rows = [row.split(",") for row in csv.strip().splitlines()]
        
        for i, row in enumerate(rows):
            for j, cell_text in enumerate(row):
                cell = ws.cell(row=row_num, column=j+1)
                cell.value = cell_text.strip()
                cell.border = border
                cell.alignment = center_align
                
                if i == 0:
                    cell.fill = header_fill
                    cell.font = header_font
                else:
                    cell.font = body_font
            
            row_num += 1
        row_num += 1

    for col in ws.columns:
        max_length = 0
        col_letter = col[0].column_letter
        for cell in col:
            try:
                if len(str(cell.value)) > max_length:
                    max_length = len(str(cell.value))
            except:
                pass
        adjusted_width = min(max_length + 2, 50)
        ws.column_dimensions[col_letter].width = adjusted_width

    wb.save(os.path.expanduser("~/Desktop") + "/" + data.get("title", "sheet").replace(" ", "_") + ".xlsx")
    return wb

def generate_file(json_input, output_path=None):
    fmt = json_input.get("format", "docx").lower()

    if fmt == "docx":
        make_docx(json_input)
    elif fmt == "pptx":
        make_pptx(json_input)
    elif fmt == "xlsx":
        make_xlsx(json_input)
    else:
        raise ValueError("Unsupported format: " + fmt)

    filename = json_input.get("title", "document").replace(" ", "_") + "." + fmt
    full_path = os.path.expanduser("~/Desktop") + "/" + filename
    print("Created: " + full_path)
    return full_path

if __name__ == "__main__":
    test_docx = {
        "format": "docx",
        "title": "Q3 Review",
        "sections": [
            {"heading": "Executive Summary", "body": "Key findings and insights.\n• Point A\n• Point B\n• Point C"},
            {"heading": "Results", "body": "Revenue increased by 15%.\nCustomer satisfaction improved."}
        ],
        "tables": [
            {"csv": "Metric,Target,Actual\nRevenue,100M,115M\nGrowth,12%,15%"}
        ]
    }

    test_pptx = {
        "format": "pptx",
        "title": "Market Update",
        "sections": [
            {"heading": "Overview", "body": "Market trends\nCompetitive landscape\nOpportunities"},
            {"heading": "Key Metrics", "body": "Market size: $5B\nGrowth rate: 20% YoY\nMarket share: 12%"}
        ]
    }

    test_xlsx = {
        "format": "xlsx",
        "title": "Sales Data",
        "tables": [
            {"csv": "Product,Q1,Q2,Q3,Q4\nProduct A,250K,280K,310K,340K\nProduct B,180K,195K,220K,245K\nProduct C,120K,135K,155K,180K"}
        ]
    }

    generate_file(test_docx)
    generate_file(test_pptx)
    generate_file(test_xlsx)
