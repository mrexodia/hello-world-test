"""Tests for templates and card generator."""

import pytest
import tempfile
import os
from greeter.templates_engine import (
    GreetingTemplate,
    get_template,
    list_templates,
    render_template,
    TEMPLATES,
)
from greeter.card_generator import (
    generate_html_card,
    generate_svg_card,
    generate_ascii_card,
    save_html_card,
    list_themes,
)
from greeter.analytics import GreetingAnalytics, AnalyticsReport


class TestTemplates:
    
    def test_simple_template(self):
        """Test simple template rendering."""
        result = render_template("simple", "Alice", "en")
        assert result == "Hello, Alice!"
    
    def test_with_flag_template(self):
        """Test template with flag."""
        result = render_template("with_flag", "Alice", "es")
        assert "🇪🇸" in result
        assert "Hola, Alice!" in result
    
    def test_formal_template(self):
        """Test formal template."""
        result = render_template("formal", "Bob", "en")
        assert "Dear Bob" in result
        assert "Hello, Bob!" in result
        assert "Best regards" in result
    
    def test_card_template(self):
        """Test card template."""
        result = render_template("card", "Alice", "en")
        assert "╭" in result or "│" in result
        assert "Hello, Alice!" in result
    
    def test_list_templates(self):
        """Test listing templates."""
        templates = list_templates()
        assert len(templates) > 0
        assert any(t["name"] == "simple" for t in templates)
    
    def test_get_template(self):
        """Test getting template by name."""
        template = get_template("formal")
        assert template is not None
        assert template.name == "formal"
    
    def test_unknown_template_fallback(self):
        """Test fallback for unknown template."""
        result = render_template("nonexistent", "Alice", "en")
        assert "Hello, Alice!" in result


class TestCardGenerator:
    
    def test_generate_html_card(self):
        """Test HTML card generation."""
        html = generate_html_card("Alice", "en", "gradient")
        
        assert "<!DOCTYPE html>" in html
        assert "Hello, Alice!" in html
        assert "🇬🇧" in html
    
    def test_generate_html_card_themes(self):
        """Test different themes."""
        for theme in list_themes():
            html = generate_html_card("Test", "en", theme)
            assert "Hello, Test!" in html
    
    def test_save_html_card(self):
        """Test saving HTML card to file."""
        with tempfile.NamedTemporaryFile(suffix='.html', delete=False) as f:
            output_path = f.name
        
        try:
            save_html_card("Alice", output_path, "en", "ocean")
            
            with open(output_path) as f:
                content = f.read()
            
            assert "Hello, Alice!" in content
        finally:
            os.unlink(output_path)
    
    def test_generate_svg_card(self):
        """Test SVG card generation."""
        svg = generate_svg_card("Bob", "fr")
        
        assert "<svg" in svg
        assert "Bonjour, Bob!" in svg
        assert "🇫🇷" in svg
    
    def test_generate_ascii_card_fancy(self):
        """Test fancy ASCII card."""
        card = generate_ascii_card("Alice", "en", "fancy")
        
        assert "╔" in card
        assert "Hello, Alice!" in card
    
    def test_generate_ascii_card_simple(self):
        """Test simple ASCII card."""
        card = generate_ascii_card("Bob", "de", "simple")
        
        assert "+" in card or "-" in card
        assert "Hallo, Bob!" in card
    
    def test_generate_ascii_card_rounded(self):
        """Test rounded ASCII card."""
        card = generate_ascii_card("Marie", "fr", "rounded")
        
        assert "╭" in card
        assert "Bonjour, Marie!" in card


class TestAnalytics:
    
    def test_empty_report(self):
        """Test report with no data."""
        # Use a temporary database
        import tempfile
        from greeter.database import Database
        
        with tempfile.NamedTemporaryFile(suffix='.db', delete=False) as f:
            db_path = f.name
        
        try:
            db = Database(db_path)
            analytics = GreetingAnalytics(db)
            report = analytics.generate_report()
            
            assert report.total_greetings == 0
        finally:
            os.unlink(db_path)
    
    def test_report_with_data(self):
        """Test report with greeting data."""
        import tempfile
        from greeter.database import Database
        
        with tempfile.NamedTemporaryFile(suffix='.db', delete=False) as f:
            db_path = f.name
        
        try:
            db = Database(db_path)
            
            # Add some greetings
            db.save_greeting("Alice", "en", "Hello, Alice!", False)
            db.save_greeting("Bob", "es", "Hola, Bob!", False)
            db.save_greeting("Alice", "en", "Hello, Alice!", False)
            
            analytics = GreetingAnalytics(db)
            report = analytics.generate_report()
            
            assert report.total_greetings == 3
            assert report.unique_names == 2
            assert ("Alice", 2) in report.top_names
        finally:
            os.unlink(db_path)
    
    def test_insights(self):
        """Test generating insights."""
        import tempfile
        from greeter.database import Database
        
        with tempfile.NamedTemporaryFile(suffix='.db', delete=False) as f:
            db_path = f.name
        
        try:
            db = Database(db_path)
            db.save_greeting("Alice", "en", "Hello, Alice!", False)
            
            analytics = GreetingAnalytics(db)
            insights = analytics.get_insights()
            
            assert len(insights) > 0
            assert any("greeting" in i.lower() for i in insights)
        finally:
            os.unlink(db_path)
    
    def test_format_report(self):
        """Test formatted report output."""
        import tempfile
        from greeter.database import Database
        
        with tempfile.NamedTemporaryFile(suffix='.db', delete=False) as f:
            db_path = f.name
        
        try:
            db = Database(db_path)
            db.save_greeting("Test", "en", "Hello, Test!", False)
            
            analytics = GreetingAnalytics(db)
            report_text = analytics.format_report()
            
            assert "GREETING ANALYTICS" in report_text
            assert "SUMMARY" in report_text
        finally:
            os.unlink(db_path)
