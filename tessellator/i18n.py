"""Localization for every user-facing string Tessellator emits.

No literal user-facing text anywhere in the codebase: CLI output, API error
detail, and rendered templates all go through `_()` (or `ngettext()` for
plurals). Catalogs live in `tessellator/locales/<lang>/LC_MESSAGES/messages.po` and are
compiled to `.mo` by `make i18n-compile`.

The source locale is English. Adding a target locale is a catalog, not a code
change.
"""

from __future__ import annotations

import gettext
import os
from pathlib import Path

DOMAIN = "messages"
LOCALE_DIR = Path(__file__).parent / "locales"
SOURCE_LOCALE = "en"

_translation: gettext.NullTranslations = gettext.NullTranslations()


def set_locale(locale: str | None = None) -> str:
    """Bind the process translation catalog. Returns the locale actually used."""
    global _translation
    requested = locale or os.environ.get("TESSELLATOR_LOCALE") or SOURCE_LOCALE
    _translation = gettext.translation(
        DOMAIN,
        localedir=str(LOCALE_DIR),
        languages=[requested, SOURCE_LOCALE],
        fallback=True,
    )
    return requested


def _(message: str) -> str:
    """Translate a message into the active locale."""
    return _translation.gettext(message)


def ngettext(singular: str, plural: str, n: int) -> str:
    """Translate a countable message into the active locale."""
    return _translation.ngettext(singular, plural, n)


set_locale()
