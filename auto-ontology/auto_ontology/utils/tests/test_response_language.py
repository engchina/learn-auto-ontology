# SPDX-FileCopyrightText: Copyright (c) 2026 engchina
# SPDX-License-Identifier: Apache-2.0

import re

from auto_ontology.utils import response_language as rl


def test_language_directive_follows_locale() -> None:
    assert rl.language_directive(None) == ""
    assert rl.language_directive("en") == ""
    assert "in Japanese" in rl.language_directive("ja")
    assert "Simplified Chinese" in rl.language_directive("zh-CN")
    rl.set_response_locale("ja")
    try:
        assert "in Japanese" in rl.language_directive()
        # An explicit locale wins over the process-wide one.
        assert rl.language_directive("en") == ""
    finally:
        rl.set_response_locale(None)


def test_ui_text_translates_known_templates_only() -> None:
    assert rl.ui_text("Searching for: {query}", query="x") == "Searching for: x"
    assert rl.ui_text("Searching for: {query}", "ja", query="x") == "検索中: x"
    assert rl.ui_text("Unknown text", "zh") == "Unknown text"
    # Every translation keeps the template's placeholders.
    for table in rl._UI_TEXT.values():
        for en, translated in table.items():
            assert set(re.findall(r"{\w+}", en)) == set(
                re.findall(r"{\w+}", translated)
            )
