from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import cm
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, HRFlowable
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_RIGHT, TA_CENTER, TA_LEFT
from reportlab.lib.colors import HexColor


def generate_invoice_pdf(response, invoice):
    doc = SimpleDocTemplate(
        response,
        pagesize=A4,
        rightMargin=2*cm,
        leftMargin=2*cm,
        topMargin=2*cm,
        bottomMargin=2*cm,
    )

    styles = getSampleStyleSheet()
    primary = HexColor('#6366F1')
    dark = HexColor('#0F172A')
    muted = HexColor('#64748B')
    light_bg = HexColor('#F8FAFC')

    title_style = ParagraphStyle('title', parent=styles['Normal'], fontSize=28, textColor=primary, fontName='Helvetica-Bold')
    subtitle_style = ParagraphStyle('subtitle', parent=styles['Normal'], fontSize=10, textColor=muted)
    label_style = ParagraphStyle('label', parent=styles['Normal'], fontSize=9, textColor=muted, fontName='Helvetica-Bold')
    value_style = ParagraphStyle('value', parent=styles['Normal'], fontSize=10, textColor=dark)
    right_style = ParagraphStyle('right', parent=styles['Normal'], fontSize=10, textColor=dark, alignment=TA_RIGHT)
    total_style = ParagraphStyle('total', parent=styles['Normal'], fontSize=14, textColor=primary, fontName='Helvetica-Bold', alignment=TA_RIGHT)

    elements = []

    # Header
    header_data = [
        [Paragraph('LancerFlow', title_style), Paragraph(f'INVOICE', ParagraphStyle('inv', parent=styles['Normal'], fontSize=22, textColor=muted, alignment=TA_RIGHT, fontName='Helvetica-Bold'))],
        [Paragraph(f'#{invoice.invoice_number}', subtitle_style), ''],
    ]
    header_table = Table(header_data, colWidths=[10*cm, 7*cm])
    header_table.setStyle(TableStyle([
        ('ALIGN', (1, 0), (1, -1), 'RIGHT'),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
    ]))
    elements.append(header_table)
    elements.append(Spacer(1, 0.5*cm))
    elements.append(HRFlowable(width='100%', thickness=2, color=primary))
    elements.append(Spacer(1, 0.5*cm))

    # Billed To / Invoice Details
    user = invoice.user
    profile_name = f"{user.first_name} {user.last_name}".strip() or user.username
    try:
        company = user.profile.company or profile_name
        address = user.profile.address or ''
    except Exception:
        company = profile_name
        address = ''

    info_data = [
        [
            Paragraph('BILLED TO', label_style),
            '',
            Paragraph('INVOICE DETAILS', label_style),
        ],
        [
            Paragraph(invoice.client.name, value_style),
            '',
            Paragraph(f'Invoice #: {invoice.invoice_number}', value_style),
        ],
        [
            Paragraph(invoice.client.company or '', subtitle_style),
            '',
            Paragraph(f'Issue Date: {invoice.issue_date}', value_style),
        ],
        [
            Paragraph(invoice.client.email, subtitle_style),
            '',
            Paragraph(f'Due Date: {invoice.due_date}', value_style),
        ],
        [
            Paragraph(invoice.client.phone or '', subtitle_style),
            '',
            Paragraph(f'Status: {invoice.get_status_display()}', value_style),
        ],
    ]
    info_table = Table(info_data, colWidths=[9*cm, 1*cm, 7*cm])
    info_table.setStyle(TableStyle([
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
    ]))
    elements.append(info_table)
    elements.append(Spacer(1, 0.8*cm))

    # Items Table
    item_data = [['Description', 'Qty', 'Rate', 'Total']]
    for item in invoice.items.all():
        item_data.append([
            item.description,
            str(item.quantity),
            f'₹{item.rate:,.2f}',
            f'₹{item.total():,.2f}',
        ])

    item_table = Table(item_data, colWidths=[10*cm, 2*cm, 3*cm, 3*cm])
    item_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), primary),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 10),
        ('ALIGN', (1, 0), (-1, -1), 'RIGHT'),
        ('ALIGN', (0, 0), (0, -1), 'LEFT'),
        ('FONTSIZE', (0, 1), (-1, -1), 9),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [light_bg, colors.white]),
        ('GRID', (0, 0), (-1, -1), 0.5, HexColor('#E2E8F0')),
        ('TOPPADDING', (0, 0), (-1, -1), 8),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ('LEFTPADDING', (0, 0), (-1, -1), 8),
        ('RIGHTPADDING', (0, 0), (-1, -1), 8),
    ]))
    elements.append(item_table)
    elements.append(Spacer(1, 0.5*cm))

    # Totals
    subtotal = invoice.subtotal()
    tax_amount = invoice.tax_amount()
    total = invoice.total()

    totals_data = [
        ['', 'Subtotal:', f'₹{subtotal:,.2f}'],
        ['', f'Tax ({invoice.tax_percent}%):', f'₹{tax_amount:,.2f}'],
        ['', 'TOTAL:', f'₹{total:,.2f}'],
    ]
    totals_table = Table(totals_data, colWidths=[10*cm, 4*cm, 4*cm])
    totals_table.setStyle(TableStyle([
        ('ALIGN', (1, 0), (-1, -1), 'RIGHT'),
        ('FONTSIZE', (0, 0), (-1, 1), 10),
        ('FONTSIZE', (0, 2), (-1, 2), 13),
        ('FONTNAME', (0, 2), (-1, 2), 'Helvetica-Bold'),
        ('TEXTCOLOR', (0, 2), (-1, 2), primary),
        ('LINEABOVE', (1, 2), (-1, 2), 1.5, primary),
        ('TOPPADDING', (0, 0), (-1, -1), 5),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
    ]))
    elements.append(totals_table)

    if invoice.notes:
        elements.append(Spacer(1, 0.8*cm))
        elements.append(HRFlowable(width='100%', thickness=1, color=HexColor('#E2E8F0')))
        elements.append(Spacer(1, 0.3*cm))
        elements.append(Paragraph('Notes', label_style))
        elements.append(Paragraph(invoice.notes, subtitle_style))

    elements.append(Spacer(1, 1*cm))
    elements.append(HRFlowable(width='100%', thickness=1, color=primary))
    elements.append(Spacer(1, 0.3*cm))
    elements.append(Paragraph('Thank you for your business!', ParagraphStyle('footer', parent=styles['Normal'], fontSize=9, textColor=primary, alignment=TA_CENTER)))

    doc.build(elements)
