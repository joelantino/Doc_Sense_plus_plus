from docx import Document
from docx.shared import Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH
import os

def create_validation_word_file(source_md, target_docx):
    if not os.path.exists(source_md):
        print(f"Source file {source_md} not found.")
        return

    with open(source_md, 'r', encoding='utf-8') as f:
        content = f.read()

    doc = Document()
    
    # Title
    title = doc.add_heading('DocSense++ Pro: Industrial Validation & Impact Analysis', 0)
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER

    # Iterate through lines and add to doc
    lines = content.split('\n')
    for line in lines:
        line = line.strip()
        if not line:
            continue
            
        if line.startswith('# '):
            doc.add_heading(line[2:], level=1)
        elif line.startswith('## '):
            doc.add_heading(line[3:], level=2)
        elif line.startswith('### '):
            doc.add_heading(line[4:], level=3)
        elif line.startswith('> '):
            p = doc.add_paragraph()
            p.add_run(line[2:]).italic = True
        elif line.startswith('|'):
            # Simple table handling (basic row/cell)
            if '---' in line: continue
            cells = [c.strip() for c in line.split('|') if c.strip()]
            if not hasattr(doc, '_current_table'):
                doc._current_table = doc.add_table(rows=0, cols=len(cells))
                doc._current_table.style = 'Table Grid'
            
            row_cells = doc._current_table.add_row().cells
            for i, val in enumerate(cells):
                row_cells[i].text = val.replace('**', '')
        else:
            # Clean up markdown bolding
            clean_line = line.replace('**', '')
            if line.startswith('* '):
                doc.add_paragraph(clean_line[2:], style='List Bullet')
            elif line.startswith('- '):
                 doc.add_paragraph(clean_line[2:], style='List Bullet')
            else:
                p = doc.add_paragraph(clean_line)
                
                # Reset table state if we hit a normal paragraph
                if hasattr(doc, '_current_table'):
                    delattr(doc, '_current_table')

    doc.save(target_docx)
    print(f"Successfully created {target_docx}")

if __name__ == "__main__":
    create_validation_word_file('INDUSTRIAL_VALIDATION_DEED.md', 'INDUSTRIAL_VALIDATION_DEED.docx')
