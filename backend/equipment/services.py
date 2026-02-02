import pandas as pd
from io import BytesIO
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter, A4
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, Image
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from django.http import HttpResponse
from .models import Equipment, UploadHistory
import json


def parse_csv(file):
    """
    Parse uploaded CSV file and return DataFrame
    Validates required columns
    """
    try:
        df = pd.read_csv(file)
        
        # Required columns
        required_columns = ['Equipment Name', 'Type', 'Flowrate', 'Pressure', 'Temperature']
        
        # Check for required columns (case-insensitive)
        df.columns = df.columns.str.strip()
        missing = [col for col in required_columns if col not in df.columns]
        
        if missing:
            raise ValueError(f"Missing required columns: {', '.join(missing)}")
        
        # Clean data
        df['Flowrate'] = pd.to_numeric(df['Flowrate'], errors='coerce')
        df['Pressure'] = pd.to_numeric(df['Pressure'], errors='coerce')
        df['Temperature'] = pd.to_numeric(df['Temperature'], errors='coerce')
        
        # Remove rows with NaN values
        df = df.dropna()
        
        return df
    except Exception as e:
        raise ValueError(f"Error parsing CSV: {str(e)}")


def calculate_summary(equipment_queryset):
    """
    Calculate summary statistics from equipment queryset
    """
    if not equipment_queryset.exists():
        return {
            'total_count': 0,
            'avg_flowrate': 0,
            'avg_pressure': 0,
            'avg_temperature': 0,
            'type_distribution': {},
            'min_flowrate': 0,
            'max_flowrate': 0,
            'min_pressure': 0,
            'max_pressure': 0,
            'min_temperature': 0,
            'max_temperature': 0,
        }
    
    # Convert to DataFrame for easy calculations
    data = list(equipment_queryset.values('type', 'flowrate', 'pressure', 'temperature'))
    df = pd.DataFrame(data)
    
    # Type distribution
    type_counts = df['type'].value_counts().to_dict()
    
    summary = {
        'total_count': len(df),
        'avg_flowrate': round(df['flowrate'].mean(), 2),
        'avg_pressure': round(df['pressure'].mean(), 2),
        'avg_temperature': round(df['temperature'].mean(), 2),
        'type_distribution': type_counts,
        'min_flowrate': round(df['flowrate'].min(), 2),
        'max_flowrate': round(df['flowrate'].max(), 2),
        'min_pressure': round(df['pressure'].min(), 2),
        'max_pressure': round(df['pressure'].max(), 2),
        'min_temperature': round(df['temperature'].min(), 2),
        'max_temperature': round(df['temperature'].max(), 2),
    }
    
    return summary


def save_equipment_from_df(df, upload_history):
    """
    Save equipment records from DataFrame to database
    """
    equipment_list = []
    for _, row in df.iterrows():
        equipment = Equipment(
            upload_session=upload_history,
            name=row['Equipment Name'],
            type=row['Type'],
            flowrate=row['Flowrate'],
            pressure=row['Pressure'],
            temperature=row['Temperature']
        )
        equipment_list.append(equipment)
    
    Equipment.objects.bulk_create(equipment_list)
    return len(equipment_list)


def generate_pdf_report(upload_history):
    """
    Generate PDF report for an upload session
    """
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, rightMargin=72, leftMargin=72, topMargin=72, bottomMargin=72)
    
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=24,
        textColor=colors.HexColor('#2C3E50'),
        spaceAfter=30,
        alignment=1  # Center
    )
    heading_style = ParagraphStyle(
        'CustomHeading',
        parent=styles['Heading2'],
        fontSize=16,
        textColor=colors.HexColor('#34495E'),
        spaceBefore=20,
        spaceAfter=10
    )
    
    story = []
    
    # Title
    story.append(Paragraph("Chemical Equipment Report", title_style))
    story.append(Paragraph(f"File: {upload_history.filename}", styles['Normal']))
    story.append(Paragraph(f"Generated: {upload_history.uploaded_at.strftime('%Y-%m-%d %H:%M')}", styles['Normal']))
    story.append(Spacer(1, 20))
    
    # Summary Section
    story.append(Paragraph("Summary Statistics", heading_style))
    summary = upload_history.summary
    
    summary_data = [
        ['Metric', 'Value'],
        ['Total Equipment', str(summary.get('total_count', 0))],
        ['Avg Flowrate', f"{summary.get('avg_flowrate', 0):.2f}"],
        ['Avg Pressure', f"{summary.get('avg_pressure', 0):.2f}"],
        ['Avg Temperature', f"{summary.get('avg_temperature', 0):.2f}"],
    ]
    
    summary_table = Table(summary_data, colWidths=[2.5*inch, 2*inch])
    summary_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#3498DB')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 12),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.HexColor('#ECF0F1')),
        ('GRID', (0, 0), (-1, -1), 1, colors.HexColor('#BDC3C7')),
        ('FONTSIZE', (0, 1), (-1, -1), 10),
        ('TOPPADDING', (0, 1), (-1, -1), 8),
        ('BOTTOMPADDING', (0, 1), (-1, -1), 8),
    ]))
    story.append(summary_table)
    story.append(Spacer(1, 20))
    
    # Type Distribution
    story.append(Paragraph("Equipment Type Distribution", heading_style))
    type_dist = summary.get('type_distribution', {})
    type_data = [['Type', 'Count']] + [[k, str(v)] for k, v in type_dist.items()]
    
    if len(type_data) > 1:
        type_table = Table(type_data, colWidths=[2.5*inch, 1.5*inch])
        type_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#27AE60')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('GRID', (0, 0), (-1, -1), 1, colors.HexColor('#BDC3C7')),
            ('BACKGROUND', (0, 1), (-1, -1), colors.HexColor('#E8F6F3')),
            ('TOPPADDING', (0, 0), (-1, -1), 8),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ]))
        story.append(type_table)
    story.append(Spacer(1, 20))
    
    # Equipment Data Table
    story.append(Paragraph("Equipment Data", heading_style))
    
    equipment = upload_history.equipment_list.all()
    if equipment.exists():
        eq_data = [['Name', 'Type', 'Flowrate', 'Pressure', 'Temperature']]
        for eq in equipment:
            eq_data.append([eq.name, eq.type, f"{eq.flowrate:.1f}", f"{eq.pressure:.1f}", f"{eq.temperature:.1f}"])
        
        eq_table = Table(eq_data, colWidths=[1.3*inch, 1.2*inch, 1*inch, 1*inch, 1.1*inch])
        eq_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#9B59B6')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 9),
            ('GRID', (0, 0), (-1, -1), 1, colors.HexColor('#BDC3C7')),
            ('BACKGROUND', (0, 1), (-1, -1), colors.HexColor('#F5EEF8')),
            ('TOPPADDING', (0, 0), (-1, -1), 6),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.HexColor('#F5EEF8'), colors.white]),
        ]))
        story.append(eq_table)
    
    doc.build(story)
    buffer.seek(0)
    return buffer
