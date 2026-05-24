APP_STYLESHEET = """
QWidget {
    font-family: "Segoe UI", "Inter", Arial, sans-serif;
    color: #101828;
    background: #f6f8fc;
    font-size: 14px;
}

QLabel {
    background: transparent;
}

QMainWindow {
    background: transparent;
}

#AppRoot, #AppShell {
    background: #f6f8fc;
}

#MacTitleBar {
    background: #f8fafd;
    border-bottom: 1px solid #d9e1ef;
    border-top-left-radius: 18px;
    border-top-right-radius: 18px;
}

#AppShell {
    border: 1px solid #cfd8e8;
    border-radius: 18px;
}

#MacTitle {
    color: #667085;
    font-size: 12px;
    font-weight: 700;
}

#Sidebar {
    background: #eef3fb;
    border-right: 1px solid #d9e1ef;
    border-bottom-left-radius: 18px;
}

#SidebarTitle {
    font-size: 18px;
    font-weight: 800;
    color: #08236a;
}

#SidebarSubtitle {
    font-size: 11px;
    color: #287a42;
    background: #e9f8ef;
    border: 1px solid #c9ecd4;
    border-radius: 8px;
    padding: 3px 10px;
}

#NavButton {
    text-align: left;
    border: 0;
    border-radius: 8px;
    padding: 8px 10px;
    background: transparent;
    color: #344054;
    font-weight: 600;
    font-size: 13px;
    icon-size: 18px;
}

#NavButton:hover {
    background: #e8eef9;
}

#NavButton[active="true"] {
    background: #dce9ff;
    color: #1264f5;
}

#PageTitle {
    font-size: 22px;
    font-weight: 800;
    color: #111827;
}

#PageSubtitle {
    color: #667085;
    font-size: 13px;
}

#SectionTitle {
    font-size: 16px;
    font-weight: 800;
    background: transparent;
}

#StrongText, #ActionRowTitle {
    color: #101828;
    font-weight: 800;
    background: transparent;
}

#BodyText, #WarningText {
    color: #344054;
    background: transparent;
}

#MutedText, #ActionRowSubtitle {
    color: #667085;
    background: transparent;
}

#ActionRowSubtitle, #PromoTitle, #PromoHint, #PromoAuthor, #HintText {
    font-size: 12px;
}

#WarningTitle {
    color: #101828;
    font-size: 15px;
    font-weight: 800;
    background: transparent;
}

#OnboardingTitle {
    color: #101828;
    font-size: 22px;
    font-weight: 800;
    background: transparent;
}

#FiftyStepTitle {
    color: #101828;
    font-size: 20px;
    font-weight: 800;
    background: transparent;
}

#GroupCardTitleSuccess {
    color: #2da44e;
    font-weight: 800;
    background: transparent;
}

#GroupCardTitleDanger {
    color: #ef4444;
    font-weight: 800;
    background: transparent;
}

#GroupCardValue {
    color: #101828;
    font-size: 26px;
    font-weight: 800;
    background: transparent;
}

#ErrorText {
    color: #d92d20;
    background: transparent;
}

#HintText {
    color: #98a2b3;
    background: transparent;
}

#PromoTitle {
    color: #101828;
    font-weight: 800;
    background: transparent;
}

#PromoHint {
    color: #667085;
    background: transparent;
}

#PromoAuthor {
    color: #1264f5;
    font-weight: 700;
    background: transparent;
}

#PromoCard {
    background: #f8fbff;
    border: 1px solid #d7e1f2;
    border-radius: 12px;
}

#Card {
    background: #ffffff;
    border: 1px solid #dde4f0;
    border-radius: 8px;
}

#MetricLabel {
    color: #344054;
    font-weight: 700;
    padding-top: 4px;
}

#MetricValue {
    color: #101828;
    font-size: 24px;
    font-weight: 800;
}

#MetricHint {
    color: #667085;
    font-size: 11px;
}

#PrimaryButton {
    background: #1264f5;
    color: #ffffff;
    border: 0;
    border-radius: 8px;
    padding: 10px 16px;
    font-weight: 800;
}

#PrimaryButton:hover {
    background: #0b55db;
}

#SecondaryButton {
    background: #ffffff;
    color: #344054;
    border: 1px solid #d0d8e7;
    border-radius: 8px;
    padding: 10px 14px;
    font-weight: 700;
}

#SecondaryButton:hover {
    background: #f2f6fd;
}

#IconButton {
    background: #ffffff;
    color: #344054;
    border: 1px solid #d0d8e7;
    border-radius: 8px;
    padding: 0;
    font-size: 18px;
    font-weight: 800;
}

#IconButton:hover {
    background: #f2f6fd;
}

#DangerButton {
    background: #fff5f5;
    color: #d92d20;
    border: 1px solid #f4b6b6;
    border-radius: 8px;
    padding: 10px 14px;
    font-weight: 800;
}

#WarningBanner {
    background: #fff3f1;
    border: 1px solid #ffc8c2;
    border-radius: 8px;
}

#InfoBanner {
    background: #eef6ff;
    border: 1px solid #c8ddff;
    border-radius: 8px;
}

QLineEdit, QComboBox {
    background: #ffffff;
    border: 1px solid #d0d8e7;
    border-radius: 8px;
    padding: 9px 12px;
}

QProgressBar {
    border: 0;
    border-radius: 5px;
    background: #edf1f7;
    height: 10px;
    text-align: center;
}

QProgressBar::chunk {
    border-radius: 5px;
    background: #1264f5;
}

QTableWidget, QTreeWidget {
    background: #ffffff;
    alternate-background-color: #f8fafd;
    border: 1px solid #dde4f0;
    border-radius: 8px;
    gridline-color: #edf1f7;
    selection-background-color: #dce9ff;
    selection-color: #101828;
}

QHeaderView::section {
    background: #f3f6fb;
    color: #475467;
    font-weight: 700;
    border: 0;
    border-bottom: 1px solid #dde4f0;
    padding: 10px;
}

QTableCornerButton::section {
    background: #f3f6fb;
    border: 0;
    border-bottom: 1px solid #dde4f0;
}

QScrollArea {
    background: transparent;
    border: 0;
}

QScrollBar:vertical,
QScrollBar:horizontal {
    background: transparent;
    margin: 0;
}

QScrollBar:vertical {
    width: 6px;
}

QScrollBar:horizontal {
    height: 6px;
}

QScrollBar::handle:vertical,
QScrollBar::handle:horizontal {
    background: #c8d3e3;
    border-radius: 3px;
    min-height: 32px;
    min-width: 32px;
}

QScrollBar::add-line:vertical,
QScrollBar::sub-line:vertical,
QScrollBar::add-line:horizontal,
QScrollBar::sub-line:horizontal {
    height: 0;
    width: 0;
}

QScrollBar::add-page:vertical,
QScrollBar::sub-page:vertical,
QScrollBar::add-page:horizontal,
QScrollBar::sub-page:horizontal {
    background: transparent;
}

#Footer {
    background: #f8fafd;
    border-top: 1px solid #dde4f0;
    color: #667085;
    border-bottom-left-radius: 18px;
    border-bottom-right-radius: 18px;
}

#PromoImage {
    background: transparent;
    border-radius: 10px;
}

QCheckBox {
    color: #101828;
    background: transparent;
}

QCheckBox::indicator {
    background: #ffffff;
    border: 1px solid #d0d8e7;
    border-radius: 3px;
}

QCheckBox::indicator:checked {
    background: #1264f5;
    border-color: #1264f5;
}
"""


DARK_STYLESHEET = """
QWidget {
    font-family: "Segoe UI", "Inter", Arial, sans-serif;
    color: #e4e7ec;
    background: #1a1d23;
    font-size: 14px;
}

QLabel {
    background: transparent;
}

QMainWindow {
    background: transparent;
}

#AppRoot, #AppShell {
    background: #1a1d23;
}

#MacTitleBar {
    background: #1e2128;
    border-bottom: 1px solid #2d3139;
    border-top-left-radius: 18px;
    border-top-right-radius: 18px;
}

#AppShell {
    border: 1px solid #333a46;
    border-radius: 18px;
}

#MacTitle {
    color: #667085;
    font-size: 12px;
    font-weight: 700;
}

#Sidebar {
    background: #1e2128;
    border-right: 1px solid #2d3139;
    border-bottom-left-radius: 18px;
}

#SidebarTitle {
    font-size: 18px;
    font-weight: 800;
    color: #a5c8ff;
}

#SidebarSubtitle {
    font-size: 11px;
    color: #4ade80;
    background: #1a3a2a;
    border: 1px solid #2d5a3d;
    border-radius: 8px;
    padding: 3px 10px;
}

#NavButton {
    text-align: left;
    border: 0;
    border-radius: 8px;
    padding: 8px 10px;
    background: transparent;
    color: #9aa5b4;
    font-weight: 600;
    font-size: 13px;
    icon-size: 18px;
}

#NavButton:hover {
    background: #252a33;
}

#NavButton[active="true"] {
    background: #1e3a5f;
    color: #60a5fa;
}

#PageTitle {
    font-size: 22px;
    font-weight: 800;
    color: #f0f4ff;
}

#PageSubtitle {
    color: #667085;
    font-size: 13px;
}

#SectionTitle {
    font-size: 16px;
    font-weight: 800;
    background: transparent;
}

#StrongText, #ActionRowTitle {
    color: #f0f4ff;
    font-weight: 800;
    background: transparent;
}

#BodyText, #WarningText {
    color: #c9d1dc;
    background: transparent;
}

#MutedText, #ActionRowSubtitle {
    color: #9aa5b4;
    background: transparent;
}

#ActionRowSubtitle, #PromoTitle, #PromoHint, #PromoAuthor, #HintText {
    font-size: 12px;
}

#WarningTitle {
    color: #f0f4ff;
    font-size: 15px;
    font-weight: 800;
    background: transparent;
}

#OnboardingTitle {
    color: #f0f4ff;
    font-size: 22px;
    font-weight: 800;
    background: transparent;
}

#FiftyStepTitle {
    color: #f0f4ff;
    font-size: 20px;
    font-weight: 800;
    background: transparent;
}

#GroupCardTitleSuccess {
    color: #4ade80;
    font-weight: 800;
    background: transparent;
}

#GroupCardTitleDanger {
    color: #f87171;
    font-weight: 800;
    background: transparent;
}

#GroupCardValue {
    color: #e4e7ec;
    font-size: 26px;
    font-weight: 800;
    background: transparent;
}

#ErrorText {
    color: #f87171;
    background: transparent;
}

#HintText {
    color: #98a2b3;
    background: transparent;
}

#PromoTitle {
    color: #f0f4ff;
    font-weight: 800;
    background: transparent;
}

#PromoHint {
    color: #9aa5b4;
    background: transparent;
}

#PromoAuthor {
    color: #60a5fa;
    font-weight: 700;
    background: transparent;
}

#PromoCard {
    background: #222731;
    border: 1px solid #374151;
    border-radius: 12px;
}

#Card {
    background: #1e2128;
    border: 1px solid #2d3139;
    border-radius: 8px;
}

#MetricLabel {
    color: #9aa5b4;
    font-weight: 700;
    padding-top: 4px;
}

#MetricValue {
    color: #e4e7ec;
    font-size: 24px;
    font-weight: 800;
}

#MetricHint {
    color: #667085;
    font-size: 11px;
}

#PrimaryButton {
    background: #1d4ed8;
    color: #ffffff;
    border: 0;
    border-radius: 8px;
    padding: 10px 16px;
    font-weight: 800;
}

#PrimaryButton:hover {
    background: #1e40af;
}

#SecondaryButton {
    background: #252a33;
    color: #c9d1dc;
    border: 1px solid #3a4150;
    border-radius: 8px;
    padding: 10px 14px;
    font-weight: 700;
}

#SecondaryButton:hover {
    background: #2d3340;
}

#IconButton {
    background: #252a33;
    color: #c9d1dc;
    border: 1px solid #3a4150;
    border-radius: 8px;
    padding: 0;
    font-size: 18px;
    font-weight: 800;
}

#IconButton:hover {
    background: #2d3340;
}

#DangerButton {
    background: #3a1a1a;
    color: #f87171;
    border: 1px solid #7f1d1d;
    border-radius: 8px;
    padding: 10px 14px;
    font-weight: 800;
}

#WarningBanner {
    background: #2d1f1a;
    border: 1px solid #7c3a2a;
    border-radius: 8px;
}

#InfoBanner {
    background: #1a2a3d;
    border: 1px solid #1e3a5f;
    border-radius: 8px;
}

QLineEdit, QComboBox {
    background: #252a33;
    border: 1px solid #3a4150;
    border-radius: 8px;
    padding: 9px 12px;
    color: #e4e7ec;
}

QProgressBar {
    border: 0;
    border-radius: 5px;
    background: #252a33;
    height: 10px;
    text-align: center;
}

QProgressBar::chunk {
    border-radius: 5px;
    background: #1d4ed8;
}

QTableWidget, QTreeWidget {
    background: #1e2128;
    alternate-background-color: #22262f;
    border: 1px solid #2d3139;
    border-radius: 8px;
    gridline-color: #2d3139;
    selection-background-color: #1e3a5f;
    selection-color: #e4e7ec;
    color: #e4e7ec;
}

QHeaderView::section {
    background: #252a33;
    color: #9aa5b4;
    font-weight: 700;
    border: 0;
    border-bottom: 1px solid #2d3139;
    padding: 10px;
}

QTableCornerButton::section {
    background: #252a33;
    border: 0;
    border-bottom: 1px solid #2d3139;
}

QScrollArea {
    background: transparent;
    border: 0;
}

QScrollBar:vertical,
QScrollBar:horizontal {
    background: transparent;
    margin: 0;
}

QScrollBar:vertical {
    width: 6px;
}

QScrollBar:horizontal {
    height: 6px;
}

QScrollBar::handle:vertical,
QScrollBar::handle:horizontal {
    background: #3a4150;
    border-radius: 3px;
    min-height: 32px;
    min-width: 32px;
}

QScrollBar::add-line:vertical,
QScrollBar::sub-line:vertical,
QScrollBar::add-line:horizontal,
QScrollBar::sub-line:horizontal {
    height: 0;
    width: 0;
}

QScrollBar::add-page:vertical,
QScrollBar::sub-page:vertical,
QScrollBar::add-page:horizontal,
QScrollBar::sub-page:horizontal {
    background: transparent;
}

#Footer {
    background: #1e2128;
    border-top: 1px solid #2d3139;
    color: #667085;
    border-bottom-left-radius: 18px;
    border-bottom-right-radius: 18px;
}

#PromoImage {
    background: transparent;
    border-radius: 10px;
}

QCheckBox {
    color: #e4e7ec;
    background: transparent;
}

QCheckBox::indicator {
    background: #252a33;
    border: 1px solid #3a4150;
    border-radius: 3px;
}

QCheckBox::indicator:checked {
    background: #1d4ed8;
    border-color: #1d4ed8;
}
"""


def get_stylesheet(theme: str) -> str:
    """Return the appropriate stylesheet for the given theme name."""
    if theme == "dark":
        return DARK_STYLESHEET
    return APP_STYLESHEET
