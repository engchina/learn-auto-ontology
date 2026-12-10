"""章ごとの撮影手順。関数名＝章（ch02, ch03, ...）。

座標はすべて CSS px（viewport 1280x800、DPR 2）。crop は [x, y, w, h] か s.around(...) で決める。
B5 判の本文幅 148mm に 300dpi 以上で載るよう、細部の図は幅 900px 前後に切り出す。
"""

import re

from shoot import BASE, DPR, VH, VW, Shooter

NAV = ["/chat", "/discovery", "/terms", "/analysis", "/exploration", "/data", "/analytics", "/settings"]
NAV_LABEL = ["チャット", "ディスカバリー", "用語", "分析", "探索", "データ", "アナリティクス", "設定"]
SETTINGS_COL = (300, 940)  # 設定画面の本文の列（x, 幅）


def nav(s, href):
    return s.css(f'a[href="{href}"]')


def section(s, title):
    return s.page.locator("section").filter(has=s.page.get_by_text(title, exact=True)).first


def show(s, loc, top=70):
    """loc をビューポートの上から top px の位置までスクロールする。"""
    loc.scroll_into_view_if_needed()
    s.page.wait_for_timeout(300)
    y = loc.bounding_box()["y"]
    s.page.mouse.wheel(0, y - top)
    s.page.wait_for_timeout(900)


def close_dialog(s):
    dlg = s.page.locator("[role=dialog]").first
    btn = dlg.get_by_role("button", name=re.compile("閉じる|Close"))
    if btn.count():
        btn.first.click()
    else:
        dlg.locator("button").first.click()
    s.page.wait_for_timeout(800)


def settings_crop(s, *locs, pad=16):
    x, w = SETTINGS_COL
    a = s.around(*locs, pad=pad)
    return [x, a[1], w, a[3]]


# ---------------------------------------------------------------- 第1部
def ch02(s):
    p = s.page
    # サインイン画面はログインしていない別のコンテキストで撮る
    ctx = p.context.browser.new_context(viewport={"width": VW, "height": VH}, locale="ja-JP",
                                        device_scale_factor=DPR)
    q = ctx.new_page()
    q.goto(BASE + "/login", wait_until="domcontentloaded")
    q.wait_for_timeout(2500)
    t = Shooter(q, "ch02")
    email = q.locator("input[type=email], input[name=email]").first
    submit = q.locator("button[type=submit]").first
    t.shot("01_login", [
        {"loc": email, "n": 1, "label": "AUTO_ONTOLOGY_ADMIN_EMAIL", "side": "right"},
        {"loc": q.locator("input[type=password]").first, "n": 2, "label": "AUTO_ONTOLOGY_ADMIN_PASSWORD", "side": "right"},
        {"loc": submit, "n": 3, "label": "サインイン", "side": "right"},
    ], crop=t.around(q.get_by_text("Auto Ontology", exact=True).first, submit, pad=60, minw=760))
    ctx.close()
    s.go("/chat", wait="質問する", settle=1500)
    s.shot("02_first_screen", [
        {"loc": nav(s, "/chat"), "n": 1, "label": "チャット", "side": "right"},
        {"loc": p.get_by_role("button", name="新規チャット"), "n": 2, "label": "会話を新しく始める", "side": "right"},
        {"loc": p.get_by_placeholder("質問する…"), "n": 3, "label": "ここに質問を入力", "side": "top"},
        {"loc": p.get_by_text("Auto Ontology を検索", exact=False).first, "n": 4, "label": "全体検索", "side": "bottom"},
    ])


def ch03(s):
    p = s.page
    s.go("/chat", wait="質問する", settle=1500)
    marks = [{"loc": nav(s, h), "n": i + 1, "label": NAV_LABEL[i], "side": "right"} for i, h in enumerate(NAV)]
    s.shot("01_nav", marks, crop=[0, 30, 320, 420])
    p.get_by_text("Auto Ontology を検索", exact=False).first.click()
    p.wait_for_timeout(800)
    p.keyboard.type("給与")
    p.wait_for_timeout(3500)
    dlg = p.locator("[role=dialog]").first
    s.shot("02_global_search", [
        {"loc": p.get_by_placeholder("検索…").first, "n": 1, "side": "right"},
        {"loc": p.locator("[role=dialog] button", has_text="用語").first, "n": 2, "label": "種類で絞り込み", "side": "right"},
    ], crop=s.around(dlg, pad=8), dim=False)
    p.keyboard.press("Escape")
    s.go("/settings/management", wait="カタログ取り込み", settle=1500)
    aside = p.locator("aside").first
    s.shot("03_settings_menu", [
        {"loc": s.t("システム設定"), "n": 1, "label": "接続・生成・言語", "side": "right"},
        {"loc": s.t("タグ"), "n": 2, "label": "タグ・ルール", "side": "right"},
        {"loc": s.t("マネージメント"), "n": 3, "label": "ユーザー・入出力", "side": "right"},
    ], crop=[0, 40, 470, 480])
    s.go("/settings/language", wait="日本語", settle=1500)
    row = s.t("日本語").locator("xpath=ancestor::label[1] | ancestor::button[1]").first
    s.shot("04_language", [
        {"loc": row if row.count() else s.t("日本語"), "n": 1, "label": "画面と生成の言語", "side": "bottom"},
    ], crop=settings_crop(s, p.locator("h1").first, s.t("简体中文"), pad=24))


def ch04(s):
    p = s.page
    s.go("/settings/connections", wait="CONNECTION_STRINGS", settle=1500)
    sec = p.locator("main section").first
    s.shot("01_connections", [
        {"loc": s.t("oracle://hr:***"), "n": 1, "label": "パスワードは伏せて表示", "side": "bottom"},
    ], crop=settings_crop(s, p.locator("h1").first, sec, pad=20))
    s.go("/data", wait="freepdb1", settle=1500)
    s.t("freepdb1").click()
    p.wait_for_timeout(2500)
    s.shot("02_schema", [
        {"loc": s.t("freepdb1"), "n": 1, "label": "データベース", "side": "right"},
        {"loc": s.t("テーブル"), "n": 2, "label": "HR スキーマのテーブル数", "side": "bottom", "up": 1},
    ], crop=[50, 40, 900, 300])
    s.t("HR").click()
    p.wait_for_timeout(2500)
    s.shot("03_tables", [
        {"loc": s.t("HR"), "n": 1, "label": "スキーマ", "side": "right"},
        {"loc": s.t("カラム"), "n": 2, "label": "カラム数", "side": "bottom", "up": 1},
        {"loc": s.t("用語"), "n": 3, "label": "結び付いた用語の数", "side": "bottom", "up": 1},
    ], crop=[50, 40, 1230, 520])
    s.t("EMPLOYEES").click()
    p.wait_for_timeout(3000)
    s.shot("04_table", [
        {"loc": s.t("説明"), "n": 1, "label": "LLM が書いた説明", "side": "bottom", "up": 1},
        {"loc": s.t("カラム (11)", exact=False), "n": 2, "label": "カラム一覧", "side": "right"},
    ], crop=[50, 40, 1000, 760])
    s.t("SALARY").click()
    p.wait_for_timeout(3000)
    s.shot("05_column", crop=[50, 40, 1230, 760])


# ---------------------------------------------------------------- 第2部
def ch05(s):
    p = s.page
    s.go("/settings/management", wait="セマンティックコンパイル", settle=2000)
    sec = section(s, "カタログ取り込み")
    s.shot("01_catalog_ingest", [
        {"loc": s.t("データプロファイリング"), "n": 1, "side": "left", "up": 1},
        {"loc": s.t("説明の生成"), "n": 2, "side": "left", "up": 1},
    ], crop=settings_crop(s, sec))
    sec = section(s, "セマンティックコンパイル")
    show(s, sec)
    s.shot("02_compile", [
        {"loc": s.t("セマンティックコンパイルの準備ができました", exact=False), "n": 1, "label": "いまの状態", "side": "right", "up": 1},
        {"loc": s.t("セマンティックコンパイルを有効化"), "n": 2, "label": "起動時と 24 時間ごとに実行", "side": "right", "up": 1},
        {"loc": p.get_by_role("button", name="リセット"), "n": 3, "label": "最初から作り直す", "side": "left"},
    ], crop=settings_crop(s, sec))
    sec = section(s, "セマンティックレイヤー")
    show(s, sec)
    s.shot("03_semantic_flags", crop=settings_crop(s, [0, 40, 10, 750], pad=0))
    sec = section(s, "エージェント")
    show(s, sec)
    s.shot("04_agent_flags", crop=settings_crop(s, sec))


def ch06(s):
    p = s.page
    s.go("/terms", wait="従業員", settle=2000)
    s.shot("01_terms", [
        {"loc": p.locator("h2", has_text="国").first, "n": 1, "label": "用語名と説明", "side": "right"},
        {"loc": s.t("カラム属性"), "n": 2, "label": "カラム属性の数", "side": "bottom", "up": 1},
        {"loc": s.t("関連用語"), "n": 3, "label": "つながる用語の数", "side": "bottom", "up": 1},
    ], crop=[50, 40, 1230, 440])
    p.locator("h2", has_text="従業員").first.click()
    p.wait_for_timeout(3500)
    main = s.t("説明").locator("xpath=ancestor::main[1]")
    s.shot("02_term_detail", [
        {"loc": s.t("説明"), "n": 1, "side": "left", "up": 1},
        {"loc": s.t("同義語"), "n": 2, "side": "left", "up": 1},
        {"loc": s.t("エンティティ (1)"), "n": 3, "label": "元のテーブル", "side": "right", "up": 1, "dx": -260, "dy": 0},
        {"loc": s.t("関連用語 (6)"), "n": 4, "side": "bottom", "up": 1},
    ], crop=[50, 40, 1230, 760])
    attrs = s.t("カラム属性")
    show(s, attrs, top=60)
    s.shot("03_term_attributes", [
        {"loc": attrs, "n": 1, "label": "カラムごとのビジネス名と説明", "side": "right"},
    ], crop=[300, 40, 980, 760])


def ch07(s):
    p = s.page
    s.go("/exploration", settle=6000)
    p.locator("button", has_text="−").first.click()
    p.wait_for_timeout(2500)
    s.shot("01_graph", [
        {"loc": p.get_by_placeholder("用語を検索…"), "n": 1, "label": "用語を探す", "side": "bottom"},
        {"loc": p.locator("button", has_text="データオブジェクトに切り替え"), "n": 2, "label": "テーブル／カラムの表示", "side": "bottom"},
        {"loc": s.t("表示中:", exact=False), "n": 3, "label": "凡例", "side": "left", "up": 1},
    ], crop=[50, 40, 1230, 760])
    p.get_by_placeholder("用語を検索…").fill("拠点")
    p.wait_for_timeout(1500)
    p.locator("button", has_text="拠点").last.click()
    p.wait_for_timeout(4000)
    card = s.t("このセマンティックオブジェクトの情報を表示中", exact=False).locator("xpath=ancestor::*[contains(@class,'rounded')][1]")
    s.shot("02_node_card", [
        {"loc": s.t("関連用語: 5", exact=False), "n": 1, "label": "つながる用語", "side": "left"},
        {"loc": s.t("属性カラム: 5", exact=False), "n": 2, "label": "カラム", "side": "bottom"},
    ], crop=[560, 40, 720, 760])
    p.get_by_role("button", name="関連する用語を表示").click()
    p.wait_for_timeout(2500)
    dlg = p.locator("[role=dialog]").first
    s.shot("03_related", crop=s.around(dlg, pad=4), dim=False)
    close_dialog(s)
    p.wait_for_timeout(800)
    p.get_by_role("button", name="属性カラムを表示").click()
    p.wait_for_timeout(2500)
    dlg = p.locator("[role=dialog]").first
    s.shot("04_attribute_columns", crop=s.around(dlg, pad=4), dim=False)
    close_dialog(s)
    p.wait_for_timeout(800)
    p.locator("button", has_text="データオブジェクトに切り替え").click()
    p.wait_for_timeout(5000)
    p.locator("button", has_text="−").first.click()
    p.wait_for_timeout(2500)
    s.shot("05_data_objects", [
        {"loc": s.t("表示中:", exact=False), "n": 1, "label": "テーブル・カラム・SQL", "side": "left", "up": 1},
    ])


# ---------------------------------------------------------------- 第3部
CHAT_COL = [330, 40, 920, 760]


def ask(s, question, name_prefix, steps=(6, 18), new=True, timeout=240):
    """質問を送り、途中の段階と完了後の画面を撮る。完了したら True。"""
    p = s.page
    if new:
        p.get_by_role("button", name="新規チャット").click()
        p.wait_for_timeout(1500)
    before = p.get_by_text("クエリ結果", exact=True).count()
    words = p.get_by_text("Auto Ontology Agent", exact=True)
    box = p.get_by_placeholder("質問する…")
    box.fill(question)
    box.press("Enter")
    waited = 0
    for k, at in enumerate(steps):
        p.wait_for_timeout((at - waited) * 1000)
        waited = at
        if words.count():
            s.shot(f"{name_prefix}_step{k + 1}", [
                {"loc": words.last, "n": 1, "label": "いまの処理", "side": "right", "up": 1},
            ], crop=CHAT_COL)
    while waited < timeout:
        p.wait_for_timeout(3000)
        waited += 3
        if not words.count() and p.locator("button[aria-label=メッセージを送信]").count():
            break
    p.wait_for_timeout(2500)
    return p.get_by_text("クエリ結果", exact=True).count() > before


def ch10(s):
    p = s.page
    s.go("/chat", wait="質問する", settle=1500)
    ask(s, "部門ごとの従業員数と平均給与を、平均給与の高い順に教えてください。", "01")
    sql = p.get_by_text("SQL", exact=True).last
    show(s, sql, top=300)
    answer_text = sql.locator("xpath=ancestor::div[2]/preceding-sibling::div[1]")
    s.shot("02_answer", [
        {"loc": p.locator("pre, code").last, "n": 2, "label": "実行した SQL", "side": "left"},
    ], crop=CHAT_COL)
    show(s, p.get_by_text("クエリ結果", exact=True).last, top=90)
    s.shot("03_result", [
        {"loc": p.get_by_text("クエリ結果", exact=True).last, "n": 1, "label": "結果の表", "side": "right"},
        {"loc": p.get_by_text("CSV", exact=True).last, "n": 2, "label": "CSV で保存", "side": "left"},
    ], crop=CHAT_COL)
    ask(s, "そのうち、従業員が5人以上の部門だけにしてください。", "04", steps=(8,), new=False)
    show(s, p.get_by_text("SQL", exact=True).last, top=260)
    s.shot("05_followup", crop=CHAT_COL)
    ask(s, "人事データには、どんな用語がありますか？", "06", steps=(8,))
    s.shot("07_information", crop=CHAT_COL)


def dialog(s):
    return s.page.locator("[role=dialog]").last


def ch13(s):
    p = s.page
    s.go("/settings/semantic-input", wait="カスタムプロンプト", settle=1500)
    s.shot("01_semantic_input", [
        {"loc": s.t("カスタムプロンプト"), "n": 1, "label": "エージェントへの追加の指示", "side": "right"},
        {"loc": s.t("用語集の定義"), "n": 2, "label": "社内の言葉の定義", "side": "right"},
    ], crop=settings_crop(s, p.locator("h1").first, section(s, "用語集の定義"), pad=20))
    p.locator("button", has_text="追加").nth(1).click()
    p.wait_for_timeout(1200)
    d = dialog(s)
    d.get_by_placeholder("名前").fill("高給与者")
    d.locator("textarea").first.fill("給与（SALARY）が 10,000 以上の従業員。歩合（COMMISSION_PCT）は含めずに判定する。")
    p.wait_for_timeout(500)
    s.shot("02_glossary_dialog", [
        {"loc": d.get_by_placeholder("名前"), "n": 1, "side": "right"},
        {"loc": d.locator("textarea").first, "n": 2, "label": "定義を文章で書く", "side": "bottom"},
    ], crop=s.around(d, pad=6), dim=False)
    d.locator("button", has_text="保存").click()
    p.wait_for_timeout(2500)
    p.locator("button", has_text="追加").nth(0).click()
    p.wait_for_timeout(1200)
    d = dialog(s)
    d.locator("textarea").first.fill("回答の最後に、改行してから「使ったテーブル：」に続けて、SQL で読んだテーブル名を書き添えてください。")
    p.wait_for_timeout(500)
    s.shot("03_prompt_dialog", [
        {"loc": d.locator("textarea").first, "n": 1, "label": "システムプロンプトの後ろに付く", "side": "bottom"},
    ], crop=s.around(d, pad=6), dim=False)
    d.locator("button", has_text="保存").click()
    p.wait_for_timeout(2500)
    s.shot("04_saved", [
        {"loc": s.t("回答の最後に", exact=False), "n": 1, "side": "bottom"},
        {"loc": s.t("高給与者"), "n": 2, "side": "bottom"},
    ], crop=settings_crop(s, p.locator("h1").first, section(s, "用語集の定義"), pad=20))
    s.go("/chat", wait="質問する", settle=1500)
    ask(s, "高給与者は部門ごとに何人いますか？", "05", steps=())
    show(s, p.get_by_text("SQL", exact=True).last, top=300)
    s.shot("05_effect", [
        {"loc": p.locator("pre, code").last, "n": 1, "label": "定義どおりの条件", "side": "left"},
    ], crop=CHAT_COL)


def ch14(s):
    p = s.page
    s.go("/terms", wait="従業員", settle=2000)
    p.locator("h2", has_text="従業員").first.click()
    p.wait_for_timeout(3000)
    p.locator("button", has_text="編集").first.click()
    p.wait_for_timeout(2000)
    s.shot("01_term_edit", [
        {"loc": p.locator("input").filter(visible=True).first, "n": 1, "label": "用語名", "side": "bottom"},
        {"loc": p.locator("textarea").filter(visible=True).first, "n": 2, "label": "説明", "side": "bottom"},
        {"loc": p.locator("button", has_text="タグを追加").first, "n": 3, "side": "right"},
        {"loc": p.locator("button", has_text="保存").first, "n": 4, "side": "bottom"},
    ], crop=[50, 40, 1230, 600])
    p.locator("button", has_text="キャンセル").first.click()
    p.wait_for_timeout(1500)
    row = p.locator("tr", has_text="基本給").first
    show(s, row, top=300)
    table = p.locator("table", has_text="基本給").first
    row.locator('button[title^="認定を設定"]').first.click()
    p.wait_for_timeout(1200)
    # 「認定済み」の文字は隠れたツールチップにもあるので、行の下に開いたメニュー項目を位置で選ぶ。
    row_y = row.bounding_box()["y"]
    texts = p.locator("button, [role=menuitem], [role=option], li").filter(has_text="認定済み")
    item = next(texts.nth(k) for k in range(texts.count())
                if (b := texts.nth(k).bounding_box()) and b["width"] > 0 and b["y"] > row_y + 10)
    s.shot("02_certify_menu", [
        {"loc": item, "n": 1, "label": "専門家が確かめたら認定", "side": "left"},
    ], crop=s.around(table, pad=16))
    item.click()
    p.wait_for_timeout(2500)
    s.shot("03_certified", [
        {"loc": row.locator('button[title^="認定を設定"]').first, "n": 1, "label": "認定済みのバッジ", "side": "left"},
    ], crop=s.around(table, pad=16))
    s.go("/settings/tags", wait="タグ", settle=1500)
    if not s.page.get_by_text("人事コア", exact=True).count():
        p.locator("button", has_text="新しいタグを作成").first.click()
        p.wait_for_timeout(1200)
        d = dialog(s)
        d.locator("input").first.fill("人事コア")
        s.shot("04_tag_dialog", crop=s.around(d, pad=6), dim=False)
        d.locator("button", has_text="作成").click()
        p.wait_for_timeout(2500)
    s.shot("05_tags", crop=settings_crop(s, [320, 60, 900, 300], pad=0))
    s.go("/settings/zones", settle=2500)
    p.locator("button", has_text="新しいゾーンを作成").first.click()
    p.wait_for_timeout(1500)
    d = dialog(s)
    s.shot("06_zone_dialog", [
        {"loc": d.get_by_text("接続するデータ", exact=False).first, "n": 1, "label": "次の画面で対象のデータを選ぶ", "side": "bottom"},
    ], crop=s.around(d, pad=6), dim=False)
    close_dialog(s)


def ch15(s):
    p = s.page
    s.go("/analysis", wait="カスタム分析", settle=1500)
    p.locator("button", has_text="新しい SQL 分析を作成").first.click()
    p.wait_for_timeout(1500)
    d = dialog(s)
    d.get_by_placeholder("SQL 分析名").fill("部門別の人件費")
    d.locator("textarea").first.fill("部門ごとの月額人件費（給与＋歩合）の合計。歩合は SALARY × COMMISSION_PCT。")
    d.locator(".cm-content, textarea").last.click()
    p.keyboard.type("SELECT d.department_name, SUM(e.salary * (1 + NVL(e.commission_pct, 0))) AS monthly_cost\nFROM hr.employees e JOIN hr.departments d ON d.department_id = e.department_id\nGROUP BY d.department_name")
    p.wait_for_timeout(500)
    d.locator("button", has_text="SQL を検証").click()
    p.wait_for_timeout(5000)
    s.shot("01_analysis_dialog", [
        {"loc": d.get_by_placeholder("SQL 分析名"), "n": 1, "side": "right"},
        {"loc": d.locator("button", has_text="SQL を検証"), "n": 2, "label": "実行して確かめる", "side": "left"},
    ], crop=s.around(d, pad=6), dim=False)
    d.locator("button", has_text="保存").click()
    p.wait_for_timeout(3000)
    s.shot("02_analysis_list", crop=[50, 40, 1230, 400])
    s.go("/discovery", settle=2000)
    p.get_by_placeholder("検索…").fill("給与")
    p.keyboard.press("Enter")
    p.wait_for_timeout(3500)
    s.shot("03_discovery", [
        {"loc": p.get_by_placeholder("検索…"), "n": 1, "side": "bottom"},
        {"loc": s.t("フィルター"), "n": 2, "label": "種類・タグ・データで絞る", "side": "right", "dx": 30},
        {"loc": p.locator("button", has_text="ルールタグを作成").first, "n": 3, "label": "この検索条件でタグ付け", "side": "bottom"},
    ], crop=[60, 40, 1270, 640])
    s.go("/analytics", settle=3000)
    s.shot("04_analytics", [
        {"loc": s.t("質問"), "n": 1, "side": "bottom"},
        {"loc": s.t("SQL"), "n": 2, "side": "bottom"},
    ], crop=[50, 40, 1230, 420])


def ch16(s):
    p = s.page
    s.go("/settings/import-export", wait="モデルのエクスポート", settle=1500)
    s.shot("01_export", [
        {"loc": s.t("ネイティブ Auto Ontology"), "n": 1, "label": "すべて", "side": "right"},
        {"loc": s.t("Apache Ossie"), "n": 2, "label": "他のツールと共有", "side": "right"},
        {"loc": p.locator("button", has_text="エクスポート").last, "n": 3, "side": "left"},
    ], crop=settings_crop(s, section(s, "モデルのエクスポート"), pad=8))
    imp = section(s, "モデルのインポート")
    show(s, imp, top=60)
    s.shot("02_import", crop=settings_crop(s, imp, pad=8))
    s.go("/account/api-tokens", settle=2000)
    p.locator("button", has_text="新規トークン").first.click()
    p.wait_for_timeout(1200)
    d = dialog(s)
    d.locator("input").first.fill("夜間レポート")
    d.locator("button, [role=combobox]").filter(has_text="なし").first.click()
    p.wait_for_timeout(800)
    s.shot("03_token_dialog", [
        {"loc": d.locator("input").first, "n": 1, "label": "用途がわかる名前", "side": "top"},
    ], crop=s.around(d, p.locator("[role=listbox], [role=menu]").last, pad=10), dim=False)
    p.keyboard.press("Escape")
    close_dialog(s)


PROMPT = "従業員を数えるときは、部門に所属していない従業員（DEPARTMENT_ID が NULL）も「未所属」として結果に含めてください。"


def ch13c(s):
    """第13章：カスタムプロンプトを SQL に効く指示へ書き換え、効果を撮る。"""
    p = s.page
    s.ch = "ch13"
    s.go("/settings/semantic-input", wait="カスタムプロンプト", settle=1500)
    p.locator("button", has_text="編集").first.click()
    p.wait_for_timeout(1200)
    d = dialog(s)
    d.locator("textarea").first.fill(PROMPT)
    p.wait_for_timeout(500)
    s.shot("03_prompt_dialog", [
        {"loc": d.locator("textarea").first, "n": 1, "label": "システムプロンプトの後ろに付く", "side": "bottom"},
    ], crop=s.around(d, pad=6), dim=False)
    d.locator("button", has_text="保存").click()
    p.wait_for_timeout(2500)
    s.shot("04_saved", [
        {"loc": s.t("従業員を数えるときは", exact=False), "n": 1, "side": "bottom"},
        {"loc": s.t("高給与者"), "n": 2, "side": "bottom"},
    ], crop=settings_crop(s, p.locator("h1").first, section(s, "用語集の定義"), pad=20))
    s.go("/chat", wait="質問する", settle=1500)
    ask(s, "部門ごとの従業員数を教えてください。", "06", steps=())
    show(s, p.get_by_text("SQL", exact=True).last, top=300)
    s.shot("06_prompt_effect", [
        {"loc": p.locator("pre, code").last, "n": 1, "label": "指示どおり未所属も数える", "side": "top"},
    ], crop=CHAT_COL)


def ch13d(s):
    """第13章 06 を既存の会話から撮り直す（質問はしない）。"""
    p = s.page
    s.ch = "ch13"
    s.go("/chat", wait="質問する", settle=1500)
    p.get_by_text("部門ごとの従業員数を教えて", exact=False).first.click()
    p.wait_for_timeout(4000)
    show(s, p.get_by_text("SQL", exact=True).last, top=300)
    s.shot("06_prompt_effect", [
        {"loc": p.locator("pre, code").last, "n": 1, "label": "指示どおり未所属も数える", "side": "top"},
    ], crop=CHAT_COL)


def ch15b(s):
    """第15章：ディスカバリーとアナリティクスだけ撮り直す（分析は作らない）。"""
    p = s.page
    s.go("/discovery", settle=2000)
    p.get_by_placeholder("検索…").fill("給与")
    p.keyboard.press("Enter")
    p.wait_for_timeout(3500)
    s.ch = "ch15"
    s.shot("03_discovery", [
        {"loc": p.get_by_placeholder("検索…"), "n": 1, "side": "bottom"},
        {"loc": s.t("フィルター"), "n": 2, "label": "種類・タグ・データで絞る", "side": "right", "dx": 30},
        {"loc": p.locator("button", has_text="ルールタグを作成").first, "n": 3, "label": "この検索条件でタグ付け", "side": "bottom"},
    ], crop=[60, 40, 1270, 640])


def ch10b(s):
    """第10章 02 を既存の会話から撮り直す（質問はしない）。"""
    p = s.page
    s.ch = "ch10"
    s.go("/chat", wait="質問する", settle=1500)
    p.get_by_text("部門ごとの従業員数と平均給与を", exact=False).first.click()
    p.wait_for_timeout(4000)
    show(s, p.get_by_text("SQL", exact=True).first, top=300)
    s.shot("02_answer", [
        {"loc": p.get_by_text("部門マスタ", exact=False).first, "n": 1, "label": "何をしたかの説明", "side": "top"},
        {"loc": p.locator("pre, code").first, "n": 2, "label": "実行した SQL", "side": "bottom"},
    ], crop=CHAT_COL)


def probe(s):
    pass
