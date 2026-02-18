"""
Automated Report Generation Script
CodTech Internship - Task 2
"""

import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    HRFlowable, Image
)
from reportlab.lib.enums import TA_CENTER
from datetime import datetime


def read_data(filepath):
    print(f"[1] Reading data from: {filepath}")
    df = pd.read_csv(filepath)
    print(f"    Loaded {len(df)} rows and {len(df.columns)} columns.")
    return df


def analyze_data(df):
    print("[2] Analyzing data...")
    analysis = {}
    analysis['total_revenue']  = df['Revenue'].sum()
    analysis['total_expenses'] = df['Expenses'].sum()
    analysis['total_profit']   = df['Profit'].sum()
    analysis['total_units']    = df['Units_Sold'].sum()
    analysis['avg_revenue']    = df['Revenue'].mean()
    analysis['profit_margin']  = (analysis['total_profit'] / analysis['total_revenue']) * 100
    analysis['by_product'] = df.groupby('Product').agg(
        Total_Units=('Units_Sold', 'sum'),
        Total_Revenue=('Revenue', 'sum'),
        Total_Profit=('Profit', 'sum')
    ).reset_index()
    analysis['by_month'] = df.groupby('Month').agg(
        Total_Revenue=('Revenue', 'sum'),
        Total_Profit=('Profit', 'sum')
    ).reset_index()
    best_idx = analysis['by_product']['Total_Profit'].idxmax()
    analysis['best_product'] = analysis['by_product'].loc[best_idx, 'Product']
    print(f"    Total Revenue : ${analysis['total_revenue']:,.0f}")
    print(f"    Total Profit  : ${analysis['total_profit']:,.0f}")
    print(f"    Profit Margin : {analysis['profit_margin']:.1f}%")
    print(f"    Best Product  : {analysis['best_product']}")
    return analysis


def create_charts(df, analysis):
    print("[3] Creating charts...")
    chart_files = []

    # Chart 1: Revenue by Product
    fig, ax = plt.subplots(figsize=(6, 3.5))
    products = analysis['by_product']['Product']
    revenues = analysis['by_product']['Total_Revenue'] / 1000
    bars = ax.bar(products, revenues, color=['#2196F3', '#FF9800', '#4CAF50'], edgecolor='white', linewidth=1.5)
    ax.set_title('Total Revenue by Product (in $000s)', fontsize=13, fontweight='bold', pad=12)
    ax.set_ylabel('Revenue ($000s)')
    ax.set_xlabel('Product')
    for bar, val in zip(bars, revenues):
        ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 5,
                f'${val:.0f}K', ha='center', va='bottom', fontsize=9, fontweight='bold')
    ax.spines[['top', 'right']].set_visible(False)
    plt.tight_layout()
    chart1_path = 'chart_revenue_by_product.png'
    plt.savefig(chart1_path, dpi=150, bbox_inches='tight')
    plt.close()
    chart_files.append(chart1_path)
    print("    Chart 1 saved.")

    # Chart 2: Monthly Trend
    month_order = ['January', 'February', 'March', 'April', 'May', 'June']
    monthly = analysis['by_month'].copy()
    monthly['Month'] = pd.Categorical(monthly['Month'], categories=month_order, ordered=True)
    monthly = monthly.sort_values('Month')
    fig, ax = plt.subplots(figsize=(6, 3.5))
    ax.plot(monthly['Month'], monthly['Total_Profit'] / 1000,
            marker='o', color='#4CAF50', linewidth=2.5, markersize=8, label='Profit')
    ax.plot(monthly['Month'], monthly['Total_Revenue'] / 1000,
            marker='s', color='#2196F3', linewidth=2.5, markersize=8, linestyle='--', label='Revenue')
    ax.set_title('Monthly Revenue & Profit Trend ($000s)', fontsize=13, fontweight='bold', pad=12)
    ax.set_ylabel('Amount ($000s)')
    ax.set_xlabel('Month')
    ax.legend()
    ax.spines[['top', 'right']].set_visible(False)
    plt.xticks(rotation=30, ha='right')
    plt.tight_layout()
    chart2_path = 'chart_monthly_trend.png'
    plt.savefig(chart2_path, dpi=150, bbox_inches='tight')
    plt.close()
    chart_files.append(chart2_path)
    print("    Chart 2 saved.")

    return chart_files


def generate_pdf(df, analysis, chart_files, output_path):
    print(f"[4] Generating PDF report: {output_path}")
    doc = SimpleDocTemplate(
        output_path, pagesize=letter,
        rightMargin=0.75*inch, leftMargin=0.75*inch,
        topMargin=0.75*inch, bottomMargin=0.75*inch,
    )
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle('ReportTitle', parent=styles['Title'],
        fontSize=24, textColor=colors.HexColor('#1A237E'),
        spaceAfter=6, alignment=TA_CENTER, fontName='Helvetica-Bold')
    subtitle_style = ParagraphStyle('Subtitle', parent=styles['Normal'],
        fontSize=11, textColor=colors.HexColor('#546E7A'),
        alignment=TA_CENTER, spaceAfter=4)
    heading_style = ParagraphStyle('SectionHeading', parent=styles['Heading2'],
        fontSize=14, textColor=colors.HexColor('#1A237E'),
        spaceBefore=14, spaceAfter=6, fontName='Helvetica-Bold')
    body_style = ParagraphStyle('Body', parent=styles['Normal'],
        fontSize=10, textColor=colors.HexColor('#333333'),
        spaceAfter=6, leading=14)
    kpi_label_style = ParagraphStyle('KPILabel', parent=styles['Normal'],
        fontSize=9, textColor=colors.white,
        alignment=TA_CENTER, fontName='Helvetica-Bold')
    kpi_value_style = ParagraphStyle('KPIValue', parent=styles['Normal'],
        fontSize=16, textColor=colors.white,
        alignment=TA_CENTER, fontName='Helvetica-Bold')

    story = []
    story.append(Spacer(1, 0.2*inch))
    story.append(Paragraph("SALES PERFORMANCE REPORT", title_style))
    story.append(Paragraph("CodTech Internship — Task 2: Automated Report Generation", subtitle_style))
    story.append(Paragraph(f"Generated on: {datetime.now().strftime('%B %d, %Y at %I:%M %p')}", subtitle_style))
    story.append(Spacer(1, 0.1*inch))
    story.append(HRFlowable(width="100%", thickness=2, color=colors.HexColor('#1A237E')))
    story.append(Spacer(1, 0.15*inch))

    story.append(Paragraph("Executive Summary", heading_style))
    kpi_data = [
        [Paragraph("TOTAL REVENUE", kpi_label_style),
         Paragraph("TOTAL PROFIT", kpi_label_style),
         Paragraph("PROFIT MARGIN", kpi_label_style),
         Paragraph("UNITS SOLD", kpi_label_style)],
        [Paragraph(f"${analysis['total_revenue']:,.0f}", kpi_value_style),
         Paragraph(f"${analysis['total_profit']:,.0f}", kpi_value_style),
         Paragraph(f"{analysis['profit_margin']:.1f}%", kpi_value_style),
         Paragraph(f"{analysis['total_units']:,}", kpi_value_style)],
    ]
    kpi_table = Table(kpi_data, colWidths=[1.6*inch]*4, rowHeights=[0.35*inch, 0.55*inch])
    kpi_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), colors.HexColor('#1A237E')),
        ('BACKGROUND', (0,1), (0,1), colors.HexColor('#283593')),
        ('BACKGROUND', (1,1), (1,1), colors.HexColor('#388E3C')),
        ('BACKGROUND', (2,1), (2,1), colors.HexColor('#F57C00')),
        ('BACKGROUND', (3,1), (3,1), colors.HexColor('#1565C0')),
        ('ALIGN', (0,0), (-1,-1), 'CENTER'),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('GRID', (0,0), (-1,-1), 0.5, colors.white),
    ]))
    story.append(kpi_table)
    story.append(Spacer(1, 0.1*inch))
    story.append(Paragraph(
        f"The report covers sales data for <b>6 months (January to June)</b> across 3 product lines. "
        f"The best-performing product by total profit is <b>{analysis['best_product']}</b>. "
        f"Overall, the business achieved a healthy profit margin of <b>{analysis['profit_margin']:.1f}%</b>.",
        body_style))

    story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor('#BBDEFB')))
    story.append(Paragraph("Visual Analysis", heading_style))
    chart_row = [[Image(chart_files[0], width=3.3*inch, height=2.2*inch),
                  Image(chart_files[1], width=3.3*inch, height=2.2*inch)]]
    chart_table = Table(chart_row, colWidths=[3.5*inch, 3.5*inch])
    chart_table.setStyle(TableStyle([
        ('ALIGN', (0,0), (-1,-1), 'CENTER'),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
    ]))
    story.append(chart_table)
    story.append(Spacer(1, 0.1*inch))

    story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor('#BBDEFB')))
    story.append(Paragraph("Product Performance Breakdown", heading_style))
    prod_df = analysis['by_product']
    prod_table_data = [['Product', 'Units Sold', 'Total Revenue', 'Total Profit', 'Profit %']]
    for _, row in prod_df.iterrows():
        margin = (row['Total_Profit'] / row['Total_Revenue']) * 100
        prod_table_data.append([row['Product'], f"{row['Total_Units']:,}",
            f"${row['Total_Revenue']:,.0f}", f"${row['Total_Profit']:,.0f}", f"{margin:.1f}%"])
    prod_table = Table(prod_table_data, colWidths=[1.4*inch,1.2*inch,1.4*inch,1.4*inch,1.1*inch])
    prod_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#1A237E')),
        ('TEXTCOLOR', (0,0), (-1,0), colors.white),
        ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
        ('FONTSIZE', (0,0), (-1,-1), 10),
        ('ALIGN', (1,0), (-1,-1), 'CENTER'),
        ('ALIGN', (0,0), (0,-1), 'LEFT'),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.HexColor('#E8EAF6'), colors.white]),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#C5CAE9')),
        ('ROWHEIGHT', (0,0), (-1,-1), 22),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('LEFTPADDING', (0,0), (-1,-1), 8),
    ]))
    story.append(prod_table)

    story.append(Spacer(1, 0.15*inch))
    story.append(Paragraph("Monthly Revenue & Profit Summary", heading_style))
    month_order = ['January','February','March','April','May','June']
    monthly = analysis['by_month'].copy()
    monthly['Month'] = pd.Categorical(monthly['Month'], categories=month_order, ordered=True)
    monthly = monthly.sort_values('Month')
    monthly_table_data = [['Month', 'Total Revenue', 'Total Profit', 'Profit Margin']]
    for _, row in monthly.iterrows():
        margin = (row['Total_Profit'] / row['Total_Revenue']) * 100
        monthly_table_data.append([row['Month'], f"${row['Total_Revenue']:,.0f}",
            f"${row['Total_Profit']:,.0f}", f"{margin:.1f}%"])
    monthly_table = Table(monthly_table_data, colWidths=[1.6*inch]*4)
    monthly_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#1A237E')),
        ('TEXTCOLOR', (0,0), (-1,0), colors.white),
        ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
        ('FONTSIZE', (0,0), (-1,-1), 10),
        ('ALIGN', (1,0), (-1,-1), 'CENTER'),
        ('ALIGN', (0,0), (0,-1), 'LEFT'),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.HexColor('#E8F5E9'), colors.white]),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#C8E6C9')),
        ('ROWHEIGHT', (0,0), (-1,-1), 22),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('LEFTPADDING', (0,0), (-1,-1), 8),
    ]))
    story.append(monthly_table)

    story.append(Spacer(1, 0.15*inch))
    story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor('#BBDEFB')))
    story.append(Paragraph("Key Findings & Observations", heading_style))
    best_month_idx = monthly['Total_Profit'].idxmax()
    best_month = monthly.loc[best_month_idx, 'Month']
    findings = [
        f"<b>Top Product:</b> {analysis['best_product']} generated the highest total profit.",
        f"<b>Best Month:</b> {best_month} recorded the highest monthly profit.",
        f"<b>Profit Margin:</b> Overall margin of {analysis['profit_margin']:.1f}% shows strong efficiency.",
        f"<b>Growth Trend:</b> Revenue and profit grew consistently from January through June.",
        f"<b>Units Sold:</b> {analysis['total_units']:,} total units sold across all products.",
    ]
    for finding in findings:
        story.append(Paragraph(f"• {finding}", body_style))

    story.append(Spacer(1, 0.2*inch))
    story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor('#1A237E')))
    footer_style = ParagraphStyle('Footer', parent=styles['Normal'],
        fontSize=8, textColor=colors.grey, alignment=TA_CENTER)
    story.append(Paragraph(
        f"Report generated automatically by report_generator.py | CodTech Internship Task 2 | {datetime.now().strftime('%Y')}",
        footer_style))

    doc.build(story)
    print(f"[OK] PDF successfully saved to: {output_path}")


if __name__ == "__main__":
    INPUT_CSV  = "sales_data.csv"
    OUTPUT_PDF = "sales_report.pdf"

    df       = read_data(INPUT_CSV)
    analysis = analyze_data(df)
    charts   = create_charts(df, analysis)
    generate_pdf(df, analysis, charts, OUTPUT_PDF)

    print("\nDone! Open 'sales_report.pdf' to view your report.")