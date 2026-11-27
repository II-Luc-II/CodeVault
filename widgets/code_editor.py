from PySide6.QtCore import Qt, QRect, QSize
from PySide6.QtGui import (
    QColor,
    QPainter,
    QTextFormat,
    QFontDatabase,
)

from PySide6.QtWidgets import (
    QWidget,
    QPlainTextEdit,
    QTextEdit,
)

from widgets.syntax_highlighter import SyntaxHighlighter


class LineNumberArea(QWidget):

    def __init__(self, editor):
        super().__init__(editor)

        self.editor = editor

    def sizeHint(self):
        return QSize(
            self.editor.line_number_area_width(),
            0
        )

    def paintEvent(self, event):
        self.editor.line_number_area_paint_event(event)


class CodeEditor(QPlainTextEdit):

    def __init__(self, parent=None):
        super().__init__(parent)

        self.editor_theme = "dark"
        self.syntax_background = "#272822"
        self.syntax_highlight = "#49483e"
        self.line_number_area = LineNumberArea(self)

        # Police monospace
        font = QFontDatabase.systemFont(
            QFontDatabase.SystemFont.FixedFont
        )

        font.setPointSize(13)
        self.setFont(font)

        self.setLineWrapMode(
            QPlainTextEdit.LineWrapMode.NoWrap
        )

        self.setPlaceholderText(
            "# Saisissez votre code ici..."
        )

        self.update_tab_width()

        # Connexion des événements
        self.blockCountChanged.connect(
            self.update_line_number_area_width
        )

        self.updateRequest.connect(
            self.update_line_number_area
        )

        self.cursorPositionChanged.connect(
            self.highlight_current_line
        )

        # Coloration syntaxique
        self.highlighter = SyntaxHighlighter(
            self.document()
        )

        self.update_line_number_area_width()
        self.highlight_current_line()

    def update_tab_width(self):

        self.setTabStopDistance(
            self.fontMetrics().horizontalAdvance(" ") * 4
        )

    # ==========================================
    # NUMÉROTATION DES LIGNES
    # ==========================================

    def line_number_area_width(self):

        digits = len(str(max(1, self.blockCount())))

        return (
            16
            + self.fontMetrics().horizontalAdvance("9")
            * digits
        )

    def update_line_number_area_width(self, *_):

        self.setViewportMargins(
            self.line_number_area_width(),
            0,
            0,
            0
        )

    def update_line_number_area(self, rect, dy):

        if dy:
            self.line_number_area.scroll(0, dy)

        else:
            self.line_number_area.update(
                0,
                rect.y(),
                self.line_number_area.width(),
                rect.height()
            )

        if rect.contains(self.viewport().rect()):
            self.update_line_number_area_width()

    def resizeEvent(self, event):

        super().resizeEvent(event)

        rect = self.contentsRect()

        self.line_number_area.setGeometry(
            QRect(
                rect.left(),
                rect.top(),
                self.line_number_area_width(),
                rect.height()
            )
        )

    def line_number_area_paint_event(self, event):

        painter = QPainter(self.line_number_area)

        # Couleurs adaptées au thème
        background = QColor(self.syntax_background)

        brightness = (
                             background.red() * 299
                             + background.green() * 587
                             + background.blue() * 114
                     ) / 1000

        if brightness > 128:

            background_color = background.darker(105)
            number_color = QColor("#62666d")

        else:

            background_color = background.lighter(115)
            number_color = QColor("#a0a4ad")

        painter.fillRect(
            event.rect(),
            background_color
        )

        painter.setFont(self.font())
        painter.setPen(number_color)

        block = self.firstVisibleBlock()
        block_number = block.blockNumber()

        top = round(
            self.blockBoundingGeometry(block)
            .translated(self.contentOffset())
            .top()
        )

        bottom = top + round(
            self.blockBoundingRect(block).height()
        )

        while block.isValid() and top <= event.rect().bottom():

            if block.isVisible() and bottom >= event.rect().top():
                number = str(block_number + 1)

                painter.drawText(
                    0,
                    top,
                    self.line_number_area.width() - 6,
                    self.fontMetrics().height(),
                    Qt.AlignmentFlag.AlignRight,
                    number
                )

            block = block.next()
            top = bottom

            if block.isValid():
                bottom = top + round(
                    self.blockBoundingRect(block).height()
                )

            block_number += 1
    # ==========================================
    # LIGNE ACTIVE
    # ==========================================

    def highlight_current_line(self):

        extra_selections = []

        if not self.isReadOnly():
            selection = QTextEdit.ExtraSelection()

            line_color = QColor(self.syntax_highlight)

            selection.format.setBackground(line_color)

            selection.format.setProperty(
                QTextFormat.Property.FullWidthSelection,
                True
            )

            selection.cursor = self.textCursor()
            selection.cursor.clearSelection()

            extra_selections.append(selection)

        self.setExtraSelections(extra_selections)

    # ==========================================
    # LANGAGE
    # ==========================================

    def set_language(self, language):

        self.highlighter.set_language(language)

    # ==========================================
    # INDENTATION AUTOMATIQUE
    # ==========================================

    def keyPressEvent(self, event):

        if event.key() == Qt.Key.Key_Tab:

            self.insertPlainText("    ")
            return

        if event.key() in (
            Qt.Key.Key_Return,
            Qt.Key.Key_Enter,
        ):

            cursor = self.textCursor()

            line = cursor.block().text()

            before_cursor = line[
                :cursor.positionInBlock()
            ]

            indentation = before_cursor[
                :len(before_cursor)
                - len(before_cursor.lstrip(" \t"))
            ]

            if before_cursor.rstrip().endswith(
                (":", "{")
            ):
                indentation += "    "

            self.insertPlainText(
                "\n" + indentation
            )

            return

        super().keyPressEvent(event)

    # ==========================================
    # ZOOM
    # ==========================================

    def wheelEvent(self, event):

        if event.modifiers() & (
            Qt.KeyboardModifier.ControlModifier
            | Qt.KeyboardModifier.MetaModifier
        ):

            if event.angleDelta().y() > 0:
                self.zoomIn(1)

            elif self.font().pointSize() > 8:
                self.zoomOut(1)

            self.update_tab_width()
            self.update_line_number_area_width()

            event.accept()
            return

        super().wheelEvent(event)

    # ==========================================
    # Thèmes
    # ==========================================

    def set_theme(self, theme):

        self.editor_theme = theme

        self.highlight_current_line()

        self.line_number_area.update()

        self.viewport().update()

    # ==========================================
    # Styles okf text
    # ==========================================

    def set_syntax_theme(self, style_name):

        self.highlighter.set_style(style_name)

        style = self.highlighter.style

        self.syntax_background = style.background_color

        self.syntax_highlight = (
                style.highlight_color or "#808080"
        )

        self.setStyleSheet(f"""
            QPlainTextEdit {{
                background-color: {self.syntax_background};
            }}
        """)

        self.highlight_current_line()
        self.line_number_area.update()
        self.viewport().update()
