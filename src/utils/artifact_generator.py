import os
from reportlab.lib.pagesizes import LETTER
from reportlab.pdfgen import canvas
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle

class ArtifactGenerator:
    def __init__(self, output_dir="data/artifacts"):
        self.output_dir = output_dir
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def generate_report(self, state: dict):
        """
        Generates a professional PDF summary of the document analysis.
        """
        safe_path = os.path.basename(state.get('document_path', 'doc')).replace('.', '_')
        filename = f"Analysis_Report_{safe_path}.pdf"
        filepath = os.path.join(self.output_dir, filename)
        
        doc = SimpleDocTemplate(filepath, pagesize=LETTER)
        styles = getSampleStyleSheet()
        story = []

        # 1. Title
        story.append(Paragraph(f"DocSense++ Cognitive Analysis Report", styles['Title']))
        story.append(Spacer(1, 12))

        # 2. Executive Metadata
        story.append(Paragraph(f"<b>Document Category:</b> {state.get('doc_type', 'Unknown')}", styles['Normal']))
        story.append(Paragraph(f"<b>Validation Integrity:</b> {state.get('validation_score', 0.0)*100:.1f}%", styles['Normal']))
        story.append(Spacer(1, 12))

        # 3. Fraud & Risk Assessment
        if state.get('fraud_alerts'):
            story.append(Paragraph("🛡️ Fraud & Risk Assessment", styles['Heading2']))
            for alert in state['fraud_alerts']:
                story.append(Paragraph(f"<font color='red'>{alert}</font>", styles['Normal']))
            story.append(Spacer(1, 12))

        # 4. Summary
        story.append(Paragraph("Executive Summary", styles['Heading2']))
        story.append(Paragraph(state.get('summary', 'No summary available.'), styles['Normal']))
        story.append(Spacer(1, 12))

        # 5. Extraction Table
        story.append(Paragraph("Extracted Key Entities", styles['Heading2']))
        entities = state.get('entities', {})
        data = [["Entity", "Value"]]
        for k, v in entities.items():
            data.append([str(k), str(v)])
        
        t = Table(data, colWidths=[150, 300])
        t.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.cadetblue),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        story.append(t)
        story.append(Spacer(1, 12))

        # 6. Semantic Cross-References
        if state.get('cross_refs'):
            story.append(Paragraph("🧠 Related Knowledge Base Hits", styles['Heading2']))
            for ref in state['cross_refs']:
                meta = ref.get('metadata', {})
                story.append(Paragraph(f"• Found match in <b>{meta.get('filename', 'Unknown')}</b> (Relevance: {ref.get('score', 0):.2f})", styles['Normal']))
            story.append(Spacer(1, 12))

        # 7. Privacy & Redaction
        if state.get('redacted_text'):
            story.append(Paragraph("🔒 Privacy-Secure Preview (Redacted)", styles['Heading2']))
            text_preview = state['redacted_text'][:1000] + "..."
            story.append(Paragraph(text_preview.replace('\n', '<br/>'), styles['Italic']))
            story.append(Spacer(1, 12))

        # 8. Compliance
        story.append(Paragraph("⚖️ Compliance Audit Log", styles['Heading2']))
        compliance = state.get('compliance_results', [])
        for item in compliance:
            story.append(Paragraph(f"• {item}", styles['Normal']))
            
        doc.build(story)
        return filepath
