from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.dml.color import RGBColor
import os
import logging
from config import OUTPUT_DIR

logger = logging.getLogger(__name__)

class PPTXGenerator:
    """Professional PowerPoint presentation generator"""
    
    # Color schemes
    COLORS = {
        'professional_v1': {
            'primary': RGBColor(0, 51, 102),      # Dark blue
            'secondary': RGBColor(70, 130, 180),  # Steel blue
            'accent': RGBColor(255, 140, 0),      # Dark orange
            'text': RGBColor(32, 32, 32)          # Dark gray
        },
        'modern_v2': {
            'primary': RGBColor(46, 204, 113),    # Emerald
            'secondary': RGBColor(52, 152, 219),  # Blue
            'accent': RGBColor(155, 89, 182),     # Purple
            'text': RGBColor(44, 62, 80)          # Dark slate
        },
        'minimalist_v3': {
            'primary': RGBColor(44, 62, 80),      # Charcoal
            'secondary': RGBColor(127, 140, 141), # Asbestos
            'accent': RGBColor(192, 57, 43),      # Pomegranate
            'text': RGBColor(52, 73, 94)          # Midnight blue
        }
    }
    
    def __init__(self, template_name="professional_v1"):
        self.template_name = template_name
        self.colors = self.COLORS.get(template_name, self.COLORS['professional_v1'])
        self.prs = Presentation()
        self.prs.slide_width = Inches(10)
        self.prs.slide_height = Inches(7.5)
        logger.info(f"Initialized PPTX generator with template: {template_name}")
        
    def add_title_slide(self, title: str, subtitle: str = ""):
        """Add title slide"""
        slide_layout = self.prs.slide_layouts[0]
        slide = self.prs.slides.add_slide(slide_layout)
        
        # Add background color
        background = slide.background
        fill = background.fill
        fill.solid()
        fill.fore_color.rgb = self.colors['primary']
        
        # Set title and subtitle
        title_shape = slide.shapes.title
        subtitle_shape = slide.placeholders[1]
        
        title_shape.text = title
        if subtitle:
            subtitle_shape.text = subtitle
        
        # Style title
        for paragraph in title_shape.text_frame.paragraphs:
            paragraph.font.size = Pt(54)
            paragraph.font.bold = True
            paragraph.font.color.rgb = RGBColor(255, 255, 255)  # White
            paragraph.alignment = PP_ALIGN.CENTER
        
        # Style subtitle
        if subtitle_shape.has_text_frame:
            for paragraph in subtitle_shape.text_frame.paragraphs:
                paragraph.font.size = Pt(32)
                paragraph.font.color.rgb = RGBColor(220, 220, 220)  # Light gray
                paragraph.alignment = PP_ALIGN.CENTER
    
    def add_content_slide(self, title: str, content_list: list):
        """Add content slide with bullets"""
        slide_layout = self.prs.slide_layouts[1]
        slide = self.prs.slides.add_slide(slide_layout)
        
        # Title
        title_shape = slide.shapes.title
        title_shape.text = title
        for paragraph in title_shape.text_frame.paragraphs:
            paragraph.font.size = Pt(44)
            paragraph.font.bold = True
            paragraph.font.color.rgb = self.colors['primary']
        
        # Content
        body_shape = slide.placeholders[1]
        text_frame = body_shape.text_frame
        text_frame.clear()
        
        for i, item in enumerate(content_list):
            if i == 0:
                p = text_frame.paragraphs[0]
            else:
                p = text_frame.add_paragraph()
            
            p.text = item
            p.level = 0
            p.font.size = Pt(24)
            p.font.color.rgb = self.colors['text']
            p.space_before = Pt(8)
            p.space_after = Pt(8)
    
    def add_two_column_slide(self, title: str, left_content: list, right_content: list):
        """Add two-column layout slide"""
        slide_layout = self.prs.slide_layouts[6]  # Blank
        slide = self.prs.slides.add_slide(slide_layout)
        
        # Add title
        left = Inches(0.5)
        top = Inches(0.5)
        width = Inches(9)
        height = Inches(0.8)
        title_box = slide.shapes.add_textbox(left, top, width, height)
        title_frame = title_box.text_frame
        p = title_frame.paragraphs[0]
        p.text = title
        p.font.size = Pt(44)
        p.font.bold = True
        p.font.color.rgb = self.colors['primary']
        
        # Left column
        left_box = slide.shapes.add_textbox(Inches(0.5), Inches(1.5), Inches(4.5), Inches(5.5))
        left_frame = left_box.text_frame
        left_frame.word_wrap = True
        for i, item in enumerate(left_content):
            if i == 0:
                p = left_frame.paragraphs[0]
            else:
                p = left_frame.add_paragraph()
            p.text = item
            p.font.size = Pt(18)
            p.font.color.rgb = self.colors['text']
        
        # Right column
        right_box = slide.shapes.add_textbox(Inches(5.2), Inches(1.5), Inches(4.5), Inches(5.5))
        right_frame = right_box.text_frame
        right_frame.word_wrap = True
        for i, item in enumerate(right_content):
            if i == 0:
                p = right_frame.paragraphs[0]
            else:
                p = right_frame.add_paragraph()
            p.text = item
            p.font.size = Pt(18)
            p.font.color.rgb = self.colors['text']
    
    def add_conclusion_slide(self, title: str = "Thank You", content: str = ""):
        """Add conclusion/thank you slide"""
        slide_layout = self.prs.slide_layouts[6]
        slide = self.prs.slides.add_slide(slide_layout)
        
        # Background
        background = slide.background
        fill = background.fill
        fill.solid()
        fill.fore_color.rgb = self.colors['accent']
        
        # Title
        left = Inches(1)
        top = Inches(2.5)
        width = Inches(8)
        height = Inches(1.5)
        title_box = slide.shapes.add_textbox(left, top, width, height)
        title_frame = title_box.text_frame
        title_frame.word_wrap = True
        p = title_frame.paragraphs[0]
        p.text = title
        p.font.size = Pt(54)
        p.font.bold = True
        p.font.color.rgb = RGBColor(255, 255, 255)
        p.alignment = PP_ALIGN.CENTER
        
        # Content
        if content:
            content_box = slide.shapes.add_textbox(left, top + Inches(1.5), width, Inches(2))
            content_frame = content_box.text_frame
            content_frame.word_wrap = True
            p = content_frame.paragraphs[0]
            p.text = content
            p.font.size = Pt(24)
            p.font.color.rgb = RGBColor(255, 255, 255)
            p.alignment = PP_ALIGN.CENTER
    
    def save(self, filename: str = None) -> str:
        """Save presentation"""
        os.makedirs(OUTPUT_DIR, exist_ok=True)
        
        if filename is None:
            from datetime import datetime
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"presentation_{timestamp}.pptx"
        
        filepath = os.path.join(OUTPUT_DIR, filename)
        self.prs.save(filepath)
        logger.info(f"✓ Presentation saved: {filepath}")
        return filepath
