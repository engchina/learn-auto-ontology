# SPDX-FileCopyrightText: Copyright (c) 2026 engchina
# SPDX-License-Identifier: Apache-2.0

"""The language user-facing LLM output is written in, chosen by the UI locale."""

_LANGUAGE_NAMES = {"ja": "Japanese", "zh": "Simplified Chinese"}
# How the product's own nouns read in each language, so the model does not
# leave "Term" untranslated inside otherwise translated text.
_GLOSSARY = {
    "ja": "Term=用語, attribute=属性, metric=指標",
    "zh": "Term=术语, attribute=属性, metric=指标",
}

# ponytail: process-wide, set per question by the chat worker subprocess, which
# runs one question at a time. Callers that serve concurrent requests in one
# process pass the locale explicitly to `language_directive` instead.
_current_locale: str | None = None


def set_response_locale(locale: str | None) -> None:
    """Set the locale for the question this process is answering now."""
    global _current_locale
    _current_locale = locale


def language_directive(locale: str | None = None) -> str:
    """A system-prompt suffix naming the output language, or "" for English.

    Falls back to the locale set with `set_response_locale` when none is given.
    """
    code = (locale or _current_locale or "").split("-")[0].lower()
    name = _LANGUAGE_NAMES.get(code)
    if name is None:
        return ""
    return (
        f"\n\nOutput language: write every piece of natural-language text meant for "
        f"the user in {name}, whatever language the question or data is in. That "
        f"includes every business name you create (Term, attribute and metric "
        f"names: translate them even when they mirror a table name such as "
        f"JOB_HISTORY), descriptions, answers, explanations, clarifying questions, "
        f"chart titles and axis labels. English examples in these instructions only "
        f"show the style; do not copy their language. Use this glossary: "
        f"{_GLOSSARY[code]}. Keep SQL, code, the physical database table and column "
        f"names you quote, JSON keys, enum values, and data values exactly as they are."
    )


# Fixed English strings the chat stream shows the user, keyed by their English
# template. ponytail: a dict, not gettext; move to catalogs if this grows.
_UI_TEXT: dict[str, dict[str, str]] = {
    "ja": {
        "Searching the data and writing SQL": "データを検索して SQL を作成中",
        "Formatting response": "回答を整形中",
        "SQL could not be constructed": "SQL を作成できませんでした",
        "Looking up the catalog: {query}": "カタログを参照中: {query}",
        "everything": "すべて",
        "Looking through past conversations: {query}": "過去の会話を確認中: {query}",
        "Searching for: {query}": "検索中: {query}",
        "Reading turn {turn} of {conversation}.": "{conversation} のターン {turn} を読み込み中。",
        "Running a query to check the data.": "データ確認のためクエリを実行中。",
        "Predicting with KumoRFM.": "KumoRFM で予測中。",
        "Searching a saved result for: {pattern}": "保存済みの結果を検索中: {pattern}",
        "Answering from what is recorded, without a query.": "クエリを使わず、記録済みの情報から回答します。",
        "Submitting the final query.": "最終クエリを送信中。",
        "The executed query returned no matching rows.": "実行したクエリに一致する行はありませんでした。",
        "The executed result is: {row}.": "実行結果: {row}。",
        "Only part of the result is available. The first {shown} rows are:": "結果の一部のみ取得できました。先頭 {shown} 行:",
        "The executed query returned {rows} rows:": "実行したクエリは {rows} 行を返しました:",
        "The executed query returned {rows} rows. The first {shown} are:": "実行したクエリは {rows} 行を返しました。先頭 {shown} 行:",
        "The attached result rows are the source of truth for the full set.": "全件は添付の結果行を正としてください。",
        "Note: the database returned only part of the result, so figures above may not cover every row.": "注意: データベースは結果の一部しか返さなかったため、上記の数値はすべての行を網羅していない可能性があります。",
        "The query was accepted without being run, so there is no result to report.": "クエリは実行されずに受理されたため、報告できる結果はありません。",
    },
    "zh": {
        "Searching the data and writing SQL": "正在检索数据并编写 SQL",
        "Formatting response": "正在整理回答",
        "SQL could not be constructed": "无法构建 SQL",
        "Looking up the catalog: {query}": "正在查阅目录：{query}",
        "everything": "全部",
        "Looking through past conversations: {query}": "正在查看历史对话：{query}",
        "Searching for: {query}": "正在搜索：{query}",
        "Reading turn {turn} of {conversation}.": "正在读取 {conversation} 的第 {turn} 轮。",
        "Running a query to check the data.": "正在运行查询以核对数据。",
        "Predicting with KumoRFM.": "正在使用 KumoRFM 预测。",
        "Searching a saved result for: {pattern}": "正在已保存的结果中搜索：{pattern}",
        "Answering from what is recorded, without a query.": "不执行查询，直接根据已记录的信息回答。",
        "Submitting the final query.": "正在提交最终查询。",
        "The executed query returned no matching rows.": "执行的查询没有返回匹配的行。",
        "The executed result is: {row}.": "执行结果：{row}。",
        "Only part of the result is available. The first {shown} rows are:": "仅获取到部分结果。前 {shown} 行：",
        "The executed query returned {rows} rows:": "执行的查询返回了 {rows} 行：",
        "The executed query returned {rows} rows. The first {shown} are:": "执行的查询返回了 {rows} 行。前 {shown} 行：",
        "The attached result rows are the source of truth for the full set.": "完整结果以附带的结果行为准。",
        "Note: the database returned only part of the result, so figures above may not cover every row.": "注意：数据库只返回了部分结果，以上数字可能未覆盖所有行。",
        "The query was accepted without being run, so there is no result to report.": "查询已被接受但未执行，因此没有可报告的结果。",
    },
}


def ui_text(template: str, locale: str | None = None, **params: object) -> str:
    """*template* in the response locale (see `language_directive`), formatted."""
    code = (locale or _current_locale or "").split("-")[0].lower()
    return _UI_TEXT.get(code, {}).get(template, template).format(**params)
