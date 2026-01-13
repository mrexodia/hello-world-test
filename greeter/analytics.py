"""Analytics and insights for greeting data."""

from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional
from collections import Counter
from dataclasses import dataclass
from .database import Database
from .greeter import Greeter


@dataclass
class AnalyticsReport:
    """Analytics report for greetings."""
    period: str
    total_greetings: int
    unique_names: int
    top_names: List[tuple]
    top_languages: List[tuple]
    greetings_by_hour: Dict[int, int]
    greetings_by_day: Dict[str, int]
    average_per_day: float
    most_active_hour: int
    most_active_day: str
    language_diversity: float  # 0-1 score
    
    def to_dict(self) -> dict:
        return {
            "period": self.period,
            "total_greetings": self.total_greetings,
            "unique_names": self.unique_names,
            "top_names": self.top_names,
            "top_languages": self.top_languages,
            "greetings_by_hour": self.greetings_by_hour,
            "greetings_by_day": self.greetings_by_day,
            "average_per_day": self.average_per_day,
            "most_active_hour": self.most_active_hour,
            "most_active_day": self.most_active_day,
            "language_diversity": self.language_diversity,
        }


class GreetingAnalytics:
    """Analyze greeting patterns and generate insights."""
    
    def __init__(self, db: Optional[Database] = None):
        self.db = db or Database()
    
    def get_all_greetings(self, limit: int = 10000) -> List:
        """Get all greetings from database."""
        return self.db.get_history(limit=limit)
    
    def generate_report(self, days: int = 30) -> AnalyticsReport:
        """Generate an analytics report for the specified period."""
        records = self.get_all_greetings()
        
        if not records:
            return AnalyticsReport(
                period=f"Last {days} days",
                total_greetings=0,
                unique_names=0,
                top_names=[],
                top_languages=[],
                greetings_by_hour={},
                greetings_by_day={},
                average_per_day=0,
                most_active_hour=0,
                most_active_day="N/A",
                language_diversity=0,
            )
        
        # Filter by date
        cutoff = datetime.now() - timedelta(days=days)
        records = [r for r in records if r.created_at >= cutoff]
        
        # Basic stats
        names = [r.name for r in records]
        languages = [r.language for r in records]
        
        name_counts = Counter(names)
        language_counts = Counter(languages)
        
        # Time-based analysis
        hours = Counter(r.created_at.hour for r in records)
        days_of_week = Counter(r.created_at.strftime("%A") for r in records)
        
        # Calculate metrics
        unique_names = len(set(names))
        total = len(records)
        
        # Language diversity (simple ratio)
        if len(language_counts) > 1:
            # Diversity = number of languages used / total possible
            diversity = min(1.0, len(language_counts) / 10)  # Normalize to 10 languages
        else:
            diversity = 0
        
        # Most active periods
        most_active_hour = max(hours.keys(), key=lambda h: hours[h]) if hours else 0
        most_active_day = max(days_of_week.keys(), key=lambda d: days_of_week[d]) if days_of_week else "N/A"
        
        return AnalyticsReport(
            period=f"Last {days} days",
            total_greetings=total,
            unique_names=unique_names,
            top_names=name_counts.most_common(10),
            top_languages=language_counts.most_common(10),
            greetings_by_hour=dict(hours),
            greetings_by_day=dict(days_of_week),
            average_per_day=total / days if days > 0 else 0,
            most_active_hour=most_active_hour,
            most_active_day=most_active_day,
            language_diversity=diversity,
        )
    
    def get_insights(self, days: int = 30) -> List[str]:
        """Generate human-readable insights."""
        report = self.generate_report(days)
        insights = []
        
        if report.total_greetings == 0:
            return ["No greetings recorded yet. Start greeting!"]
        
        # Total greetings
        insights.append(
            f"📊 You've sent {report.total_greetings} greetings in the last {days} days"
        )
        
        # Average per day
        if report.average_per_day >= 1:
            insights.append(
                f"📈 That's an average of {report.average_per_day:.1f} greetings per day"
            )
        
        # Top name
        if report.top_names:
            top_name, count = report.top_names[0]
            insights.append(
                f"👤 Most greeted: {top_name} ({count} times)"
            )
        
        # Top language
        if report.top_languages:
            top_lang, count = report.top_languages[0]
            lang_name = Greeter.LANGUAGE_NAMES.get(top_lang, top_lang)
            flag = Greeter.FLAGS.get(top_lang, "🌍")
            insights.append(
                f"{flag} Favorite language: {lang_name} ({count} greetings)"
            )
        
        # Language diversity
        if len(report.top_languages) > 1:
            lang_count = len(report.top_languages)
            insights.append(
                f"🌍 You've used {lang_count} different languages"
            )
        
        # Most active time
        hour = report.most_active_hour
        period = "morning" if 5 <= hour < 12 else "afternoon" if 12 <= hour < 17 else "evening" if 17 <= hour < 21 else "night"
        insights.append(
            f"⏰ Most active time: {hour}:00 ({period})"
        )
        
        # Most active day
        if report.most_active_day != "N/A":
            insights.append(
                f"📅 Most active day: {report.most_active_day}"
            )
        
        return insights
    
    def format_report(self, days: int = 30) -> str:
        """Format a full analytics report as text."""
        report = self.generate_report(days)
        insights = self.get_insights(days)
        
        lines = [
            "╔══════════════════════════════════════════╗",
            "║        📊 GREETING ANALYTICS             ║",
            "╚══════════════════════════════════════════╝",
            "",
            f"Period: {report.period}",
            "",
            "─" * 44,
            "SUMMARY",
            "─" * 44,
            f"  Total greetings:  {report.total_greetings}",
            f"  Unique names:     {report.unique_names}",
            f"  Daily average:    {report.average_per_day:.1f}",
            "",
        ]
        
        if report.top_names:
            lines.extend([
                "─" * 44,
                "TOP NAMES",
                "─" * 44,
            ])
            for name, count in report.top_names[:5]:
                bar = "█" * min(count, 20)
                lines.append(f"  {name:15} {bar} {count}")
            lines.append("")
        
        if report.top_languages:
            lines.extend([
                "─" * 44,
                "TOP LANGUAGES",
                "─" * 44,
            ])
            for lang, count in report.top_languages[:5]:
                flag = Greeter.FLAGS.get(lang, "🌍")
                name = Greeter.LANGUAGE_NAMES.get(lang, lang)
                bar = "█" * min(count, 20)
                lines.append(f"  {flag} {name:12} {bar} {count}")
            lines.append("")
        
        lines.extend([
            "─" * 44,
            "INSIGHTS",
            "─" * 44,
        ])
        for insight in insights:
            lines.append(f"  {insight}")
        
        lines.append("")
        
        return "\n".join(lines)
