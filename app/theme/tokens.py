"""Design token tema scuro Tracegen (pagine scure, testo leggibile)."""

BG = "#121416"
PANEL = "#1C1F22"
SURFACE = "#262A2D"
BORDER = "#363B3E"
TEXT = "#E5E7EB"
TEXT_DIM = "#9CA3AF"
ACCENT = "#6B8F71"
ACCENT_BG = "#354B3D"
WARN = "#BBA476"
# Libro: pagine scure, inchiostro chiaro (contrasto alto)
PAGE_BG = "#242A31"
PAGE_INK = "#F5F2EA"
PAGE_INK_DIM = "#AAB0B6"
PAGE_INK_USED = "#7A828A"
PAGE_NUM = "#9AA1A8"
# Anteprima carta (non design editoriale definitivo)
PAPER_PRESETS = {
    "scura": {"bg": "#242A31", "ink": "#F5F2EA", "dim": "#AAB0B6", "used": "#7A828A", "num": "#9AA1A8"},
    "chiara": {"bg": "#F4F1EA", "ink": "#1C1F22", "dim": "#6B7280", "used": "#9CA3AF", "num": "#6B7280"},
}
SPINE = "#3A4046"
SIDEBAR_ACTIVE = "#34473E"
HOVER_UNDERLINE = "#B7D0BB"

# Retrocompatibilita nomi storici
PAPER = PAGE_BG
PAPER_INK = PAGE_INK
PAPER_NUM = PAGE_NUM

QSS = f"""
QMainWindow, QDialog {{
  background: {BG};
  color: {TEXT};
  font-family: "Segoe UI";
  font-size: 12px;
}}
QWidget#centralRoot, QFrame#sidebar, QFrame#topbar, QFrame#statusBarFrame {{
  background: {BG};
  color: {TEXT};
  font-family: "Segoe UI";
}}
QFrame#sidebar {{
  background: {PANEL};
  border-right: 1px solid {BORDER};
}}
QFrame#topbar, QFrame#statusBarFrame {{
  background: #1C1E21;
  border-bottom: 1px solid {BORDER};
}}
QPushButton[class="nav"] {{
  text-align: left;
  padding: 8px 12px;
  border: none;
  border-radius: 4px;
  color: #C5CBD0;
  background: transparent;
}}
QPushButton[class="nav"]:hover {{ background: {SURFACE}; }}
QPushButton[class="nav"][active="true"] {{
  background: {SIDEBAR_ACTIVE};
  color: #EEF5EF;
}}
QPushButton[class="primary"] {{
  background: {ACCENT_BG};
  color: #E3EEE5;
  border: none;
  border-radius: 4px;
  padding: 8px 12px;
}}
QPushButton[class="primary"]:hover {{ background: #3F5A48; }}
QPushButton[class="tool"] {{
  background: #3A4045;
  color: #F0F2F4;
  border: 1px solid #4A5156;
  border-radius: 4px;
  padding: 6px 10px;
  min-width: 28px;
}}
QPushButton[class="tool"]:hover {{ background: #4A5258; }}
QPushButton[class="tool"]:disabled {{
  color: #7A848C;
  background: #2A2F33;
  border: 1px solid #33383C;
}}
QComboBox, QLineEdit, QSpinBox {{
  background: {SURFACE};
  border: 1px solid {BORDER};
  border-radius: 4px;
  padding: 4px 8px;
  color: {TEXT};
}}
QListWidget, QTreeWidget, QTableWidget, QTextEdit, QPlainTextEdit {{
  background: {SURFACE};
  border: 1px solid {BORDER};
  color: {TEXT};
}}
QHeaderView::section {{
  background: {PANEL};
  color: {TEXT_DIM};
  border: none;
  padding: 4px;
}}
QLabel {{ color: {TEXT}; background: transparent; }}
QLabel#dim {{ color: {TEXT_DIM}; }}
QLabel#warn {{ color: {WARN}; }}
QLabel#traceText {{
  color: {TEXT};
  background: transparent;
  font-family: Georgia, "Times New Roman", serif;
  font-size: 16px;
}}
QFrame#paperPage {{
  background: {PAGE_BG};
  border: 1px solid {BORDER};
}}
QWidget#paperBody {{
  background: {PAGE_BG};
}}
QLabel#pageWord {{
  color: {PAGE_INK};
  background: transparent;
  font-family: Georgia, "Times New Roman", serif;
  font-size: 14px;
}}
QLabel#pageWord[state="used"] {{ color: {PAGE_INK_USED}; }}
QLabel#pageWord[state="blocked"] {{ color: {PAGE_INK_DIM}; }}
QLabel#pageWord[state="ok"]:hover {{ color: {HOVER_UNDERLINE}; }}
QLabel#pageNum {{ color: {PAGE_NUM}; font-size: 10px; background: transparent; }}
QSplitter::handle {{ background: {BORDER}; width: 2px; height: 2px; }}
QScrollArea {{ border: none; background: transparent; }}
QWidget#bookShell {{
  background: #0E1012;
  border: 1px solid {BORDER};
  border-radius: 6px;
}}
QWidget#tracePanel {{
  background: {PANEL};
  border-left: 1px solid {BORDER};
}}
"""
