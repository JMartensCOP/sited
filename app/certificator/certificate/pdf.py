"""PDF certificate generation."""

from datetime import datetime
from io import BytesIO
from pathlib import Path
from typing import Any

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
)
from reportlab.graphics.barcode.qr import QrCodeWidget
from reportlab.graphics.shapes import Drawing


def generate_certificate_pdf(
    manifest: dict[str, Any],
    inventory: dict[str, Any],
    test_results: list[dict[str, Any]],
    qr_data: str,
    output_path: Path | None = None
) -> bytes:
    """Generate a PDF certificate from test results.
    
    Args:
        manifest: The manifest dictionary.
        inventory: Hardware inventory dictionary.
        test_results: List of test result dictionaries.
        qr_data: Data to encode in QR code.
        output_path: Optional path to save PDF.
        
    Returns:
        PDF bytes.
    """
    buffer = BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=20*mm,
        leftMargin=20*mm,
        topMargin=15*mm,
        bottomMargin=15*mm
    )
    
    styles = getSampleStyleSheet()
    story = []
    
    # Title
    title_style = ParagraphStyle(
        'Title',
        parent=styles['Title'],
        fontSize=24,
        spaceAfter=10*mm,
        alignment=1  # Center
    )
    story.append(Paragraph("HARDWARE CERTIFICATION REPORT", title_style))
    
    # System info + QR code
    system_info = inventory.get("system", {})
    machine_id = manifest.get("machine_id", {})
    
    qr = QrCodeWidget(qr_data)
    qr_drawing = Drawing(40*mm, 40*mm)
    qr_drawing.add(qr)
    
    info_data = [
        [f"System: {system_info.get('manufacturer', 'Unknown')} {system_info.get('product_name', '')}", qr_drawing],
        [f"Serial: {machine_id.get('serial_number', 'Unknown')}", ""],
        [f"UUID: {machine_id.get('uuid', 'Unknown')}", ""],
        [f"Date: {manifest.get('generated_at', 'Unknown')}", ""],
        [f"Site: {manifest.get('site_id', 'Unknown')}", ""],
        [f"Profile: {manifest.get('profile_name', manifest.get('profile_id', 'Unknown'))}", ""],
    ]
    
    info_table = Table(info_data, colWidths=[120*mm, 45*mm])
    info_table.setStyle(TableStyle([
        ('SPAN', (1, 0), (1, 5)),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('ALIGN', (1, 0), (1, -1), 'RIGHT'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
    ]))
    story.append(info_table)
    story.append(Spacer(1, 10*mm))
    
    # Overall status
    status = manifest.get("overall_status", "UNKNOWN")
    status_color = {
        "PASS": colors.green,
        "FAIL": colors.red,
        "WARN": colors.orange,
        "ERROR": colors.red,
    }.get(status, colors.gray)
    
    status_style = ParagraphStyle(
        'Status',
        parent=styles['Heading1'],
        fontSize=20,
        alignment=1,
        textColor=status_color
    )
    story.append(Paragraph(f"OVERALL RESULT: {status}", status_style))
    story.append(Spacer(1, 10*mm))
    
    # Inventory summary
    story.append(Paragraph("SYSTEM INVENTORY", styles['Heading2']))
    
    cpu = inventory.get("cpu", {})
    memory = inventory.get("memory", {})
    storage = inventory.get("storage", {})
    network = inventory.get("network", {})
    
    inv_lines = [
        f"CPU: {cpu.get('model_name', 'Unknown')} ({cpu.get('total_cores', '?')} cores)",
        f"RAM: {memory.get('total_human', 'Unknown')}",
    ]
    
    for dev in storage.get("devices", [])[:3]:
        inv_lines.append(f"Storage: {dev.get('model', 'Unknown')} {dev.get('size_human', '')}")
    
    for iface in network.get("interfaces", [])[:2]:
        if not iface.get("is_virtual", True):
            inv_lines.append(f"Network: {iface.get('name', 'Unknown')}")
    
    for line in inv_lines:
        story.append(Paragraph(line, styles['Normal']))
    
    story.append(Spacer(1, 10*mm))
    
    # Test results table
    story.append(Paragraph("TEST RESULTS", styles['Heading2']))
    
    test_data = [["Test", "Status", "Duration", "Details"]]
    for test in test_results:
        status_symbol = {
            "PASS": "✓",
            "FAIL": "✗",
            "WARN": "⚠",
            "ERROR": "✗",
            "SKIPPED": "○"
        }.get(test.get("status", ""), "?")
        
        test_data.append([
            test.get("test_name", test.get("test_id", "Unknown")),
            f"{status_symbol} {test.get('status', 'UNKNOWN')}",
            f"{test.get('duration_seconds', 0):.1f}s",
            test.get("details", "")[:40]
        ])
    
    test_table = Table(test_data, colWidths=[50*mm, 25*mm, 25*mm, 60*mm])
    test_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (1, 0), (2, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 9),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 6),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.Color(0.95, 0.95, 0.95)]),
    ]))
    story.append(test_table)
    story.append(Spacer(1, 10*mm))
    
    # Summary
    total_tests = len(test_results)
    passed = sum(1 for t in test_results if t.get("status") == "PASS")
    warnings = sum(1 for t in test_results if t.get("status") == "WARN")
    errors = sum(1 for t in test_results if t.get("status") in ("FAIL", "ERROR"))
    
    total_duration = manifest.get("total_duration_seconds", 0)
    duration_str = f"{int(total_duration // 60)} min {int(total_duration % 60)} sec"
    
    story.append(Paragraph(
        f"Total Duration: {duration_str} | "
        f"Tests Passed: {passed}/{total_tests} | "
        f"Warnings: {warnings} | Errors: {errors}",
        styles['Normal']
    ))
    story.append(Spacer(1, 10*mm))
    
    # Verification info
    story.append(Paragraph("VERIFICATION", styles['Heading2']))
    story.append(Paragraph(f"Bundle ID: {manifest.get('manifest_id', 'Unknown')}", styles['Normal']))
    story.append(Paragraph(f"Certificator Version: {manifest.get('certificator_version', 'Unknown')}", styles['Normal']))
    story.append(Spacer(1, 5*mm))
    
    footer_style = ParagraphStyle(
        'Footer',
        parent=styles['Normal'],
        fontSize=8,
        textColor=colors.grey
    )
    story.append(Paragraph(
        "Generated by Certificator | This document is cryptographically signed. "
        "Any modification invalidates the signature.",
        footer_style
    ))
    
    doc.build(story)
    
    pdf_bytes = buffer.getvalue()
    buffer.close()
    
    if output_path:
        output_path.write_bytes(pdf_bytes)
    
    return pdf_bytes

