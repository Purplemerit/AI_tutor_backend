'''def detect_complexity_level(user_text: str) -> str:
    text_lower = user_text.lower()
    
    five_yo_keywords = ["5 year", "five year", "kid", "child", "small", "young"]
    beginner_keywords = ["beginner", "newbie", "start", "new to", "first time"]
    intermediate_keywords = ["intermediate", "some experience", "know basics"]
    advanced_keywords = ["advanced", "expert", "pro", "professional", "senior"]
    
    if any(kw in text_lower for kw in five_yo_keywords):
        return "5_YEARS_OLD"
    if any(kw in text_lower for kw in advanced_keywords):
        return "ADVANCED"
    if any(kw in text_lower for kw in intermediate_keywords):
        return "INTERMEDIATE"
    if any(kw in text_lower for kw in beginner_keywords):
        return "BEGINNER"
    
    return "BEGINNER"
'''

def detect_complexity_level(user_text: str) -> str:
    """
    Dynamically detect complexity level from EVERY query.
    Supports natural language phrases indicating expertise level.
    """
    text_lower = user_text.lower()
    
    # 5-YEAR-OLD indicators
    five_yo_keywords = [
        "5 year", "five year", "kid", "child", "small", "young",
        "as i am 5", "like i'm 5", "explain like 5", "eli5",
        "very simple", "super simple", "easiest way"
    ]
    
    # ADVANCED indicators
    advanced_keywords = [
        "advanced", "expert", "pro", "professional", "senior",
        "years of experience", "year of experience", "years experience",
        "deep knowledge", "extensive experience", "technical depth",
        "3 years", "5 years", "10 years", "experienced in",
        "work in", "working in", "career in", "phd", "research",
        "detail", "in-depth", "comprehensive", "technical"
    ]
    
    # INTERMEDIATE indicators
    intermediate_keywords = [
        "intermediate", "some experience", "some knowledge",
        "basic understanding", "know basics", "familiar with",
        "heard of", "know a bit", "some background",
        "little experience", "moderate knowledge", "somewhat familiar"
    ]
    
    # BEGINNER indicators
    beginner_keywords = [
        "beginner", "newbie", "start", "new to", "first time",
        "never heard", "don't know", "no idea", "explain",
        "what is", "how does", "introduction", "basics"
    ]
    
    # Check in priority order (most specific to least specific)
    
    # 1. Check for 5-year-old level
    if any(kw in text_lower for kw in five_yo_keywords):
        return "5_YEARS_OLD"
    
    # 2. Check for advanced level (years of experience, etc.)
    if any(kw in text_lower for kw in advanced_keywords):
        return "ADVANCED"
    
    # 3. Check for intermediate level
    if any(kw in text_lower for kw in intermediate_keywords):
        return "INTERMEDIATE"
    
    # 4. Check for beginner level
    if any(kw in text_lower for kw in beginner_keywords):
        return "BEGINNER"
    
    # Default: if no indicators found, assume beginner
    return "BEGINNER"


def get_level_description(level: str) -> str:
    """Get human-readable description of level"""
    descriptions = {
        "5_YEARS_OLD": "5 Year Old - Very Simple",
        "BEGINNER": "Beginner - Simple",
        "INTERMEDIATE": "Intermediate - Technical",
        "ADVANCED": "Advanced - Deep Technical"
    }
    return descriptions.get(level, "Beginner - Simple")
