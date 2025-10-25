from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib import colors
from typing import Dict, Any
import io

class ReportGenerator:
    """Generate PDF reports for ATS analysis"""
    
    def __init__(self):
        self.styles = getSampleStyleSheet()
        self._setup_custom_styles()
    
    def _setup_custom_styles(self):
        """Setup custom paragraph styles"""
        self.styles.add(ParagraphStyle(
            name='Title',
            parent=self.styles['Heading1'],
            fontSize=24,
            spaceAfter=30,
            alignment=1,  # Center
            textColor=colors.darkblue
        ))
        
        self.styles.add(ParagraphStyle(
            name='Score',
            parent=self.styles['Heading2'],
            fontSize=36,
            spaceAfter=20,
            alignment=1,  # Center
            textColor=colors.darkgreen
        ))
        
        self.styles.add(ParagraphStyle(
            name='Section',
            parent=self.styles['Heading2'],
            fontSize=16,
            spaceAfter=12,
            textColor=colors.darkblue
        ))
    
    async def generate_pdf_report(self, analysis_data: Dict[str, Any]) -> bytes:
        """Generate PDF report from analysis data"""
        buffer = io.BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=letter)
        story = []
        
        # Title
        story.append(Paragraph("ATS-Score Analysis Report", self.styles['Title']))
        story.append(Spacer(1, 20))
        
        # Score section
        scores = analysis_data.get('scores', {})
        selection_prob = analysis_data.get('selection_probability', {})
        
        score_text = f"Final Score: {scores.get('final_score', 0)}/100"
        story.append(Paragraph(score_text, self.styles['Score']))
        
        prob_text = f"Selection Probability: {selection_prob.get('percent', 0)}% ({selection_prob.get('bucket', 'Unknown')})"
        story.append(Paragraph(prob_text, self.styles['Normal']))
        story.append(Spacer(1, 20))
        
        # Job description summary
        job = analysis_data.get('job', {})
        job_parsed = job.get('parsed', {})
        
        story.append(Paragraph("Job Description Summary", self.styles['Section']))
        story.append(Paragraph(f"<b>Title:</b> {job_parsed.get('title', 'Unknown')}", self.styles['Normal']))
        story.append(Paragraph(f"<b>Required Experience:</b> {job_parsed.get('min_experience_years', 0)} years", self.styles['Normal']))
        
        # Skills breakdown
        story.append(Spacer(1, 12))
        story.append(Paragraph("Skills Analysis", self.styles['Section']))
        
        highlights = analysis_data.get('highlights', {})
        matched_skills = highlights.get('matched_keywords', [])
        missing_skills = highlights.get('missing_keywords', [])
        
        # Matched skills table
        if matched_skills:
            story.append(Paragraph("<b>Matched Skills (Green):</b>", self.styles['Normal']))
            matched_data = [['Skill', 'Status']]
            for skill in matched_skills[:5]:  # Top 5
                matched_data.append([skill, '✓'])
            
            matched_table = Table(matched_data)
            matched_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.green),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 14),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.lightgreen),
                ('GRID', (0, 0), (-1, -1), 1, colors.black)
            ]))
            story.append(matched_table)
            story.append(Spacer(1, 12))
        
        # Missing skills table
        if missing_skills:
            story.append(Paragraph("<b>Missing Skills (Red):</b>", self.styles['Normal']))
            missing_data = [['Skill', 'Status']]
            for skill in missing_skills[:5]:  # Top 5
                missing_data.append([skill, '✗'])
            
            missing_table = Table(missing_data)
            missing_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.red),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 14),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.lightcoral),
                ('GRID', (0, 0), (-1, -1), 1, colors.black)
            ]))
            story.append(missing_table)
            story.append(Spacer(1, 12))
        
        # Recommendations
        story.append(Paragraph("Recommendations", self.styles['Section']))
        recommendations = highlights.get('recommended_phrases', [])
        for i, rec in enumerate(recommendations[:3], 1):
            story.append(Paragraph(f"{i}. {rec}", self.styles['Normal']))
        
        story.append(Spacer(1, 20))
        
        # Privacy note
        story.append(Paragraph(
            "<i>Privacy Note: This analysis is based on text similarity heuristics and open-source models. "
            "Results are estimates and should not be considered guarantees of selection.</i>",
            self.styles['Normal']
        ))
        
        # Build PDF
        doc.build(story)
        buffer.seek(0)
        return buffer.getvalue()
