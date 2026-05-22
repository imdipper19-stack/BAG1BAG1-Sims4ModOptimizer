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

QMainWindow, #AppRoot {
    background: #f6f8fc;
}

#MacTitleBar {
    background: #f8fafd;
    border-bottom: 1px solid #d9e1ef;
}

#MacTitle {
    color: #667085;
    font-size: 12px;
    font-weight: 700;
}

#Sidebar {
    background: #eef3fb;
    border-right: 1px solid #d9e1ef;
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
    padding: 8px 12px;
    background: transparent;
    color: #344054;
    font-weight: 600;
    font-size: 13px;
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

QScrollArea {
    background: transparent;
    border: 0;
}

QScrollBar:vertical {
    background: transparent;
    width: 6px;
    margin: 0;
}

QScrollBar::handle:vertical {
    background: #c8d3e3;
    border-radius: 3px;
    min-height: 32px;
}

QScrollBar::add-line:vertical,
QScrollBar::sub-line:vertical {
    height: 0;
}

QScrollBar::add-page:vertical,
QScrollBar::sub-page:vertical {
    background: transparent;
}

#Footer {
    background: #f8fafd;
    border-top: 1px solid #dde4f0;
    color: #667085;
}

#PromoImage {
    background: #eef7ff;
    border-radius: 8px;
}
"""
