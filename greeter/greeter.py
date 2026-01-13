from datetime import datetime


class Greeter:
    """A class to generate personalized greetings in multiple languages."""
    
    GREETINGS = {
        # Western European
        "en": {"morning": "Good morning", "afternoon": "Good afternoon", "evening": "Good evening", "default": "Hello"},
        "es": {"morning": "Buenos días", "afternoon": "Buenas tardes", "evening": "Buenas noches", "default": "Hola"},
        "fr": {"morning": "Bonjour", "afternoon": "Bon après-midi", "evening": "Bonsoir", "default": "Bonjour"},
        "de": {"morning": "Guten Morgen", "afternoon": "Guten Tag", "evening": "Guten Abend", "default": "Hallo"},
        "it": {"morning": "Buongiorno", "afternoon": "Buon pomeriggio", "evening": "Buonasera", "default": "Ciao"},
        "pt": {"morning": "Bom dia", "afternoon": "Boa tarde", "evening": "Boa noite", "default": "Olá"},
        "nl": {"morning": "Goedemorgen", "afternoon": "Goedemiddag", "evening": "Goedenavond", "default": "Hallo"},
        
        # Nordic
        "sv": {"morning": "God morgon", "afternoon": "God eftermiddag", "evening": "God kväll", "default": "Hej"},
        "no": {"morning": "God morgen", "afternoon": "God ettermiddag", "evening": "God kveld", "default": "Hei"},
        "da": {"morning": "Godmorgen", "afternoon": "God eftermiddag", "evening": "Godaften", "default": "Hej"},
        "fi": {"morning": "Hyvää huomenta", "afternoon": "Hyvää iltapäivää", "evening": "Hyvää iltaa", "default": "Hei"},
        
        # Eastern European
        "pl": {"morning": "Dzień dobry", "afternoon": "Dzień dobry", "evening": "Dobry wieczór", "default": "Cześć"},
        "ru": {"morning": "Доброе утро", "afternoon": "Добрый день", "evening": "Добрый вечер", "default": "Привет"},
        "uk": {"morning": "Доброго ранку", "afternoon": "Добрий день", "evening": "Добрий вечір", "default": "Привіт"},
        "cs": {"morning": "Dobré ráno", "afternoon": "Dobré odpoledne", "evening": "Dobrý večer", "default": "Ahoj"},
        
        # Asian
        "ja": {"morning": "おはようございます", "afternoon": "こんにちは", "evening": "こんばんは", "default": "こんにちは"},
        "zh": {"morning": "早上好", "afternoon": "下午好", "evening": "晚上好", "default": "你好"},
        "ko": {"morning": "좋은 아침이에요", "afternoon": "안녕하세요", "evening": "안녕하세요", "default": "안녕하세요"},
        "hi": {"morning": "सुप्रभात", "afternoon": "नमस्ते", "evening": "शुभ संध्या", "default": "नमस्ते"},
        "th": {"morning": "สวัสดีตอนเช้า", "afternoon": "สวัสดีตอนบ่าย", "evening": "สวัสดีตอนเย็น", "default": "สวัสดี"},
        "vi": {"morning": "Chào buổi sáng", "afternoon": "Chào buổi chiều", "evening": "Chào buổi tối", "default": "Xin chào"},
        
        # Middle Eastern
        "ar": {"morning": "صباح الخير", "afternoon": "مساء الخير", "evening": "مساء الخير", "default": "مرحبا"},
        "he": {"morning": "בוקר טוב", "afternoon": "צהריים טובים", "evening": "ערב טוב", "default": "שלום"},
        "tr": {"morning": "Günaydın", "afternoon": "İyi günler", "evening": "İyi akşamlar", "default": "Merhaba"},
        
        # Other
        "el": {"morning": "Καλημέρα", "afternoon": "Καλό απόγευμα", "evening": "Καλησπέρα", "default": "Γεια σου"},
        "id": {"morning": "Selamat pagi", "afternoon": "Selamat siang", "evening": "Selamat malam", "default": "Halo"},
        "ms": {"morning": "Selamat pagi", "afternoon": "Selamat petang", "evening": "Selamat malam", "default": "Halo"},
        "tl": {"morning": "Magandang umaga", "afternoon": "Magandang hapon", "evening": "Magandang gabi", "default": "Kumusta"},
        "sw": {"morning": "Habari za asubuhi", "afternoon": "Habari za mchana", "evening": "Habari za jioni", "default": "Habari"},
    }
    
    LANGUAGE_NAMES = {
        "en": "English", "es": "Spanish", "fr": "French", "de": "German",
        "it": "Italian", "pt": "Portuguese", "nl": "Dutch",
        "sv": "Swedish", "no": "Norwegian", "da": "Danish", "fi": "Finnish",
        "pl": "Polish", "ru": "Russian", "uk": "Ukrainian", "cs": "Czech",
        "ja": "Japanese", "zh": "Chinese", "ko": "Korean", "hi": "Hindi",
        "th": "Thai", "vi": "Vietnamese",
        "ar": "Arabic", "he": "Hebrew", "tr": "Turkish",
        "el": "Greek", "id": "Indonesian", "ms": "Malay", "tl": "Filipino", "sw": "Swahili",
    }
    
    FLAGS = {
        "en": "🇬🇧", "es": "🇪🇸", "fr": "🇫🇷", "de": "🇩🇪",
        "it": "🇮🇹", "pt": "🇵🇹", "nl": "🇳🇱",
        "sv": "🇸🇪", "no": "🇳🇴", "da": "🇩🇰", "fi": "🇫🇮",
        "pl": "🇵🇱", "ru": "🇷🇺", "uk": "🇺🇦", "cs": "🇨🇿",
        "ja": "🇯🇵", "zh": "🇨🇳", "ko": "🇰🇷", "hi": "🇮🇳",
        "th": "🇹🇭", "vi": "🇻🇳",
        "ar": "🇸🇦", "he": "🇮🇱", "tr": "🇹🇷",
        "el": "🇬🇷", "id": "🇮🇩", "ms": "🇲🇾", "tl": "🇵🇭", "sw": "🇰🇪",
    }
    
    def __init__(self, name="World", language="en"):
        self.name = name
        self.language = language if language in self.GREETINGS else "en"
    
    @property
    def available_languages(self):
        """Return list of supported language codes."""
        return list(self.GREETINGS.keys())
    
    @classmethod
    def get_language_info(cls):
        """Return detailed info about all languages."""
        return [
            {
                "code": code,
                "name": cls.LANGUAGE_NAMES.get(code, code),
                "flag": cls.FLAGS.get(code, "🌍"),
                "greeting": cls.GREETINGS[code]["default"],
            }
            for code in cls.GREETINGS.keys()
        ]
    
    def _get_time_of_day(self):
        """Determine the time of day based on current hour."""
        hour = datetime.now().hour
        if 5 <= hour < 12:
            return "morning"
        elif 12 <= hour < 17:
            return "afternoon"
        elif 17 <= hour < 21:
            return "evening"
        return "default"
    
    def greet(self, use_time=False):
        """Generate a greeting message."""
        greetings = self.GREETINGS[self.language]
        if use_time:
            greeting = greetings[self._get_time_of_day()]
        else:
            greeting = greetings["default"]
        return f"{greeting}, {self.name}!"
    
    @property
    def flag(self):
        """Get the flag emoji for the current language."""
        return self.FLAGS.get(self.language, "🌍")
    
    @property
    def language_name(self):
        """Get the full name of the current language."""
        return self.LANGUAGE_NAMES.get(self.language, self.language)
    
    def __repr__(self):
        return f"Greeter(name='{self.name}', language='{self.language}')"
