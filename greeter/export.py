"""Export functionality for greeting history."""

import csv
import json
from datetime import datetime
from pathlib import Path
from typing import List, Optional
from .database import Database, GreetingRecord


class Exporter:
    """Export greeting history to various formats."""
    
    def __init__(self, db: Optional[Database] = None):
        self.db = db or Database()
    
    def to_csv(self, output_path: str, limit: int = 1000) -> int:
        """
        Export greetings to CSV file.
        
        Returns:
            Number of records exported
        """
        records = self.db.get_history(limit=limit)
        
        with open(output_path, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(['ID', 'Name', 'Language', 'Greeting', 'Time-based', 'Created At'])
            
            for r in records:
                writer.writerow([
                    r.id,
                    r.name,
                    r.language,
                    r.greeting,
                    r.time_based,
                    r.created_at.isoformat(),
                ])
        
        return len(records)
    
    def to_json(self, output_path: str, limit: int = 1000, pretty: bool = True) -> int:
        """
        Export greetings to JSON file.
        
        Returns:
            Number of records exported
        """
        records = self.db.get_history(limit=limit)
        
        data = {
            "exported_at": datetime.now().isoformat(),
            "count": len(records),
            "greetings": [
                {
                    "id": r.id,
                    "name": r.name,
                    "language": r.language,
                    "greeting": r.greeting,
                    "time_based": r.time_based,
                    "created_at": r.created_at.isoformat(),
                }
                for r in records
            ]
        }
        
        with open(output_path, 'w', encoding='utf-8') as f:
            if pretty:
                json.dump(data, f, indent=2, ensure_ascii=False)
            else:
                json.dump(data, f, ensure_ascii=False)
        
        return len(records)
    
    def to_markdown(self, output_path: str, limit: int = 100) -> int:
        """
        Export greetings to Markdown file.
        
        Returns:
            Number of records exported
        """
        records = self.db.get_history(limit=limit)
        stats = self.db.get_stats()
        
        flags = {"en": "🇬🇧", "es": "🇪🇸", "fr": "🇫🇷", "de": "🇩🇪", "ja": "🇯🇵"}
        
        lines = [
            "# Greeting History Report",
            "",
            f"*Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}*",
            "",
            "## Statistics",
            "",
            f"- **Total Greetings:** {stats['total_greetings']}",
            f"- **Unique Names:** {stats['unique_names']}",
            "",
            "### By Language",
            "",
            "| Language | Count |",
            "|----------|-------|",
        ]
        
        for lang, count in stats.get('by_language', {}).items():
            flag = flags.get(lang, '🌍')
            lines.append(f"| {flag} {lang} | {count} |")
        
        lines.extend([
            "",
            "## Recent Greetings",
            "",
            "| Time | Language | Greeting |",
            "|------|----------|----------|",
        ])
        
        for r in records[:limit]:
            flag = flags.get(r.language, '🌍')
            time_str = r.created_at.strftime('%Y-%m-%d %H:%M')
            lines.append(f"| {time_str} | {flag} | {r.greeting} |")
        
        lines.append("")
        
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write('\n'.join(lines))
        
        return len(records)
    
    def to_html(self, output_path: str, limit: int = 100) -> int:
        """
        Export greetings to HTML file.
        
        Returns:
            Number of records exported
        """
        records = self.db.get_history(limit=limit)
        stats = self.db.get_stats()
        
        flags = {"en": "🇬🇧", "es": "🇪🇸", "fr": "🇫🇷", "de": "🇩🇪", "ja": "🇯🇵"}
        
        html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>Greeting History Report</title>
    <style>
        body {{ font-family: -apple-system, sans-serif; max-width: 800px; margin: 2rem auto; padding: 0 1rem; }}
        h1 {{ color: #6366f1; }}
        table {{ width: 100%; border-collapse: collapse; margin: 1rem 0; }}
        th, td {{ padding: 0.75rem; text-align: left; border-bottom: 1px solid #ddd; }}
        th {{ background: #f1f5f9; }}
        .stats {{ display: flex; gap: 2rem; margin: 1rem 0; }}
        .stat {{ background: #f1f5f9; padding: 1rem; border-radius: 0.5rem; }}
        .stat-value {{ font-size: 2rem; font-weight: bold; color: #6366f1; }}
    </style>
</head>
<body>
    <h1>🌍 Greeting History Report</h1>
    <p><em>Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</em></p>
    
    <h2>📊 Statistics</h2>
    <div class="stats">
        <div class="stat">
            <div class="stat-value">{stats['total_greetings']}</div>
            <div>Total Greetings</div>
        </div>
        <div class="stat">
            <div class="stat-value">{stats['unique_names']}</div>
            <div>Unique Names</div>
        </div>
    </div>
    
    <h2>📜 Recent Greetings</h2>
    <table>
        <thead>
            <tr><th>Time</th><th>Language</th><th>Greeting</th></tr>
        </thead>
        <tbody>
"""
        
        for r in records:
            flag = flags.get(r.language, '🌍')
            time_str = r.created_at.strftime('%Y-%m-%d %H:%M')
            html += f"            <tr><td>{time_str}</td><td>{flag}</td><td>{r.greeting}</td></tr>\n"
        
        html += """        </tbody>
    </table>
</body>
</html>
"""
        
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(html)
        
        return len(records)
