# styles.py - Global style configuration for Smart Study Planner Pro

DARK_THEME = "darkly"
LIGHT_THEME = "flatly"

# Color Palette
COLORS = {
    "dark": {
        "sidebar_bg": "#1a1d2e",
        "sidebar_hover": "#252842",
        "sidebar_active": "#4f46e5",
        "content_bg": "#0f1117",
        "card_bg": "#1a1d2e",
        "card_border": "#2d3148",
        "text_primary": "#e2e8f0",
        "text_secondary": "#94a3b8",
        "text_muted": "#64748b",
        "accent_blue": "#4f46e5",
        "accent_purple": "#7c3aed",
        "accent_green": "#10b981",
        "accent_orange": "#f59e0b",
        "accent_red": "#ef4444",
        "accent_cyan": "#06b6d4",
        "button_primary": "#4f46e5",
        "button_hover": "#6366f1",
        "input_bg": "#252842",
        "input_border": "#374151",
        "table_header": "#252842",
        "table_row": "#1a1d2e",
        "table_row_alt": "#1f2235",
    },
    "light": {
        "sidebar_bg": "#1e293b",
        "sidebar_hover": "#334155",
        "sidebar_active": "#4f46e5",
        "content_bg": "#f8fafc",
        "card_bg": "#ffffff",
        "card_border": "#e2e8f0",
        "text_primary": "#1e293b",
        "text_secondary": "#475569",
        "text_muted": "#94a3b8",
        "accent_blue": "#4f46e5",
        "accent_purple": "#7c3aed",
        "accent_green": "#10b981",
        "accent_orange": "#f59e0b",
        "accent_red": "#ef4444",
        "accent_cyan": "#06b6d4",
        "button_primary": "#4f46e5",
        "button_hover": "#6366f1",
        "input_bg": "#f1f5f9",
        "input_border": "#cbd5e1",
        "table_header": "#f1f5f9",
        "table_row": "#ffffff",
        "table_row_alt": "#f8fafc",
    }
}

# Card gradient colors for dashboard stats
STAT_CARD_COLORS = [
    {"bg": "#4f46e5", "light": "#818cf8"},  # Indigo
    {"bg": "#7c3aed", "light": "#a78bfa"},  # Violet
    {"bg": "#10b981", "light": "#34d399"},  # Emerald
    {"bg": "#f59e0b", "light": "#fbbf24"},  # Amber
    {"bg": "#ef4444", "light": "#f87171"},  # Red
    {"bg": "#06b6d4", "light": "#22d3ee"},  # Cyan
]

# Typography
FONTS = {
    "app_title": ("Segoe UI", 20, "bold"),
    "page_title": ("Segoe UI", 18, "bold"),
    "section_title": ("Segoe UI", 14, "bold"),
    "card_title": ("Segoe UI", 11, "bold"),
    "card_value": ("Segoe UI", 24, "bold"),
    "body": ("Segoe UI", 10),
    "body_bold": ("Segoe UI", 10, "bold"),
    "small": ("Segoe UI", 9),
    "sidebar_item": ("Segoe UI", 11),
    "sidebar_title": ("Segoe UI", 13, "bold"),
    "button": ("Segoe UI", 10, "bold"),
    "input": ("Segoe UI", 10),
    "label": ("Segoe UI", 10),
    "quote": ("Segoe UI", 11, "italic"),
}

# Sidebar navigation items
SIDEBAR_ITEMS = [
    {"name": "Dashboard", "icon": "📊", "page": "dashboard"},
    {"name": "Subjects", "icon": "📚", "page": "subjects"},
    {"name": "Timetable", "icon": "📅", "page": "timetable"},
    {"name": "Progress", "icon": "📈", "page": "progress"},
    {"name": "Reminders", "icon": "🔔", "page": "reminder"},
]

# Motivational quotes
MOTIVATIONAL_QUOTES = [
    "The secret of getting ahead is getting started. — Mark Twain",
    "Education is the most powerful weapon you can use to change the world. — Nelson Mandela",
    "The beautiful thing about learning is that no one can take it away from you. — B.B. King",
    "Success is the sum of small efforts, repeated day in and day out. — Robert Collier",
    "Don't watch the clock; do what it does. Keep going. — Sam Levenson",
    "The expert in anything was once a beginner. — Helen Hayes",
    "Study hard, for the well is deep and our brains are shallow. — Richard Baxter",
    "The more that you read, the more things you will know. — Dr. Seuss",
    "An investment in knowledge pays the best interest. — Benjamin Franklin",
    "There are no shortcuts to any place worth going. — Beverly Sills",
]
