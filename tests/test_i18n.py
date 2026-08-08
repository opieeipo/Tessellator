"""No user-facing string ships untranslated.

The web-side equivalent lives in the frontend lint config; this covers Python.
"""

from __future__ import annotations

import re
from pathlib import Path

from tessellator.i18n import LOCALE_DIR, SOURCE_LOCALE, _, set_locale

TARGET_LOCALES = [SOURCE_LOCALE]

MSGID = re.compile(r'^msgid "(.+)"$', re.MULTILINE)


def catalog(locale: str) -> Path:
    return LOCALE_DIR / locale / "LC_MESSAGES" / "messages.po"


def test_source_locale_resolves() -> None:
    set_locale(SOURCE_LOCALE)
    assert _("Tessellator is running.") == "Tessellator is running."


def test_every_template_string_exists_in_every_target_catalog() -> None:
    template = MSGID.findall((LOCALE_DIR / "messages.pot").read_text())
    assert template, "translation template is empty; run `make i18n-extract`"
    for locale in TARGET_LOCALES:
        present = set(MSGID.findall(catalog(locale).read_text()))
        missing = [m for m in template if m not in present]
        assert not missing, f"{locale} is missing: {missing}"


def test_no_target_catalog_has_an_empty_translation() -> None:
    """A blank msgstr silently falls back to English. Not acceptable in a
    target catalog — every key is propagated in the same change."""
    entry = re.compile(r'msgid "(.+)"\nmsgstr ""\n')
    for locale in TARGET_LOCALES:
        untranslated = entry.findall(catalog(locale).read_text())
        assert not untranslated, f"{locale} has untranslated keys: {untranslated}"
