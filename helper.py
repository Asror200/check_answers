from datetime import datetime

def parse_datetime(text: str):
    """
    Faqat aniq formatni qabul qiladi:
    YYYY-MM-DD HH:MM
    """
    return datetime.strptime(text.strip(), "%Y-%m-%d %H:%M")