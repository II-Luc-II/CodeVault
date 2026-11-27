from PySide6.QtGui import (
    QSyntaxHighlighter,
    QTextCharFormat,
    QColor,
    QFont,
)

from pygments import lex
from pygments.lexers import get_lexer_by_name
from pygments.styles import get_style_by_name
from pygments.util import ClassNotFound


class SyntaxHighlighter(QSyntaxHighlighter):

    LANGUAGES = {
        "Python": "python",
        "JavaScript": "javascript",
        "HTML": "html",
        "CSS": "css",
        "SQL": "sql",
        "JSON": "json",
        "Bash": "bash",
        "PHP": "php",
        "Java": "java",
        "C": "c",
        "C++": "cpp",
        "YAML": "yaml",
        "XML": "xml",
        "Markdown": "markdown",
        "Texte": "text",
    }

    def __init__(self, document, language="Python"):
        super().__init__(document)

        self.style = get_style_by_name("monokai")
        self.formats = {}

        self.set_language(language)

    def set_language(self, language):

        lexer_name = self.LANGUAGES.get(
            language,
            "text"
        )

        try:
            self.lexer = get_lexer_by_name(
                lexer_name,
                stripnl=False,
                ensurenl=False,
            )

        except ClassNotFound:
            self.lexer = get_lexer_by_name("text")

        self.rehighlight()

    def get_format(self, token):

        if token in self.formats:
            return self.formats[token]

        style = self.style.style_for_token(token)

        text_format = QTextCharFormat()

        if style["color"]:
            text_format.setForeground(
                QColor(f'#{style["color"]}')
            )

        if style["bold"]:
            text_format.setFontWeight(
                QFont.Weight.Bold
            )

        if style["italic"]:
            text_format.setFontItalic(True)

        if style["underline"]:
            text_format.setFontUnderline(True)

        self.formats[token] = text_format

        return text_format

    def highlightBlock(self, text):

        position = 0

        for token, value in lex(text, self.lexer):

            length = len(
                value.encode("utf-16-le")
            ) // 2

            self.setFormat(
                position,
                length,
                self.get_format(token)
            )

            position += length

    def set_style(self, style_name):

        try:
            self.style = get_style_by_name(style_name)

        except ClassNotFound:
            self.style = get_style_by_name("monokai")

        # Vider le cache des anciennes couleurs
        self.formats.clear()

        # Recalculer la coloration syntaxique
        self.rehighlight()
