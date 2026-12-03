"""Cleaning of the citizen's question, before anything else reads it.

Validated by Benj on 3 Dec. 2026 (E4 review). The question reaches the LLM
inside `<question>…</question>`: the citizen must not be able to close that
tag, nor hide text in invisible characters. The limits (empty, too long) are
checked on the cleaned text by the agent.
"""

from __future__ import annotations

import html
import re
import unicodedata

_BALISE = re.compile(r"<[^>]*>")
_ESPACES = re.compile(r"\s+")
# Control, format (zero-width spaces, bidirectional overrides), private use
# and surrogate characters: invisible or meaningless in a question.
_CATEGORIES_INVISIBLES = frozenset({"Cc", "Cf", "Co", "Cs"})


def nettoyer_question(question: str) -> str:
    """Return the question as plain, visible text, safe to put between tags.

    The six steps run in this order:
    1. HTML entities decoded first (`&lt;` would become `<` after the tag
       removal otherwise);
    2. HTML tags removed (replaced by a space, so words do not stick together);
    3. invisible characters removed (line breaks and tabs are kept for step 5);
    4. Unicode normalized (NFC: an "é" made of two characters becomes one);
    5. runs of white space, line breaks included, reduced to one space;
    6. remaining `<` and `>` replaced by `‹` and `›`: the `<question>` tag
       cannot be closed from inside.

    Known limit: a legitimate text such as "a <b> c" loses "<b>".
    """
    texte = html.unescape(question)
    texte = _BALISE.sub(" ", texte)
    texte = "".join(
        c for c in texte if c.isspace() or unicodedata.category(c) not in _CATEGORIES_INVISIBLES
    )
    texte = unicodedata.normalize("NFC", texte)
    texte = _ESPACES.sub(" ", texte).strip()
    return texte.replace("<", "‹").replace(">", "›")
