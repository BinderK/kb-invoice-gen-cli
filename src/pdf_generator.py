"""
PDF Generator class for creating invoice PDFs.
"""

import os
from pathlib import Path
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib import colors


class PDFGenerator:
    def __init__(self, output_dir: str = "output"):
        self.output_dir = output_dir
        # Ensure output directory exists
        Path(self.output_dir).mkdir(exist_ok=True)
    
    def generate_pdf(self, invoice_data: dict, filename: str) -> str:
        """Generate PDF invoice and return the full path."""
        # Ensure filename has .pdf extension
        if not filename.endswith('.pdf'):
            filename += '.pdf'
        
        # Create full path in output directory
        output_path = os.path.join(self.output_dir, filename)
        
        doc = SimpleDocTemplate(output_path, pagesize=letter)
        story = []
        
        # Get styles
        styles = getSampleStyleSheet()
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=24,
            spaceAfter=30,
            alignment=1  # Center
        )
        
        # Title
        story.append(Paragraph("INVOICE", title_style))
        story.append(Spacer(1, 20))
        
        # Business info
        business = invoice_data["business_info"]
        business_text = f"""
        <b>{business['name']}</b><br/>
        {business['address']}<br/>
        Email: {business['email']}<br/>
        Phone: {business['phone']}
        """
        story.append(Paragraph(business_text, styles['Normal']))
        story.append(Spacer(1, 20))
        
        # Invoice details
        invoice_details = f"""
        <b>Invoice #:</b> {invoice_data['invoice_number']}<br/>
        <b>Date:</b> {invoice_data['date']}<br/>
        <b>Client:</b> {invoice_data['client_info']['name']}<br/>
        <b>Email:</b> {invoice_data['client_info']['email']}
        """
        story.append(Paragraph(invoice_details, styles['Normal']))
        story.append(Spacer(1, 30))
        
        # Line items table
        table_data = [['Description', 'Hours', 'Rate', 'Total']]
        for item in invoice_data["line_items"]:
            total = item["hours"] * item["rate"]
            table_data.append([
                item["description"],
                f"{item['hours']:.2f}",
                f"${item['rate']:.2f}",
                f"${total:.2f}"
            ])
        
        # Add totals
        table_data.append(['', '', 'Subtotal:', f"${invoice_data['subtotal']:.2f}"])
        if invoice_data['tax_rate'] > 0:
            table_data.append(['', '', f"Tax ({invoice_data['tax_rate']*100:.1f}%):", f"${invoice_data['tax_amount']:.2f}"])
        table_data.append(['', '', 'TOTAL:', f"${invoice_data['total']:.2f}"])
        
        table = Table(table_data, colWidths=[3*inch, 1*inch, 1*inch, 1*inch])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 14),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('ALIGN', (0, 1), (0, -1), 'LEFT'),  # Description column left-aligned
        ]))
        
        story.append(table)
        story.append(Spacer(1, 20))
        
        # Payment terms and notes
        if invoice_data["payment_terms"]:
            story.append(Paragraph(f"<b>Payment Terms:</b> {invoice_data['payment_terms']}", styles['Normal']))
        
        if invoice_data["notes"]:
            story.append(Paragraph(f"<b>Notes:</b> {invoice_data['notes']}", styles['Normal']))
        
        # Build PDF
        doc.build(story)
        
        return output_path
