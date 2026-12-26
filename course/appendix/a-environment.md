# 付録 A　本書の環境と、日本語化のために加えた変更

[← 第 16 章](../04-operate/ch16.md) ｜ [目次](../../README.md)

本書の画面とデータは、次の環境で撮影・作成しました。上流の Auto Ontology と違う点を、ここにまとめます。

## A.1　環境

| 項目 | 内容 |
|---|---|
| Auto Ontology | [NVIDIA/auto-ontology](https://github.com/NVIDIA/auto-ontology) のコミット [`7070611`](https://github.com/NVIDIA/auto-ontology/commit/70706112b7b5fee7df449798a913c152c63307eb)（Add an Oracle Database connector）＋ A.3 の変更 |
| 実行環境 | Windows + WSL2（Ubuntu）、Docker Compose |
| データソース | Oracle Database 26ai Free（コンテナ）、プラガブル DB `freepdb1` の HR サンプルスキーマ（7 テーブル＋ビュー `EMP_DETAILS_VIEW`）。用意のしかたは第 2 章 |
| 推論モデル | OpenAI 互換のエンドポイント経由の推論モデル（`REASONING` / `NON_REASONING`） |
| 埋め込み | `bge-m3`（1024 次元） |
| リランク | `bge-reranker-v2-m3` |
| ポート | Web アプリ 3100、バックエンド 3101、取り込みサービス 3102、Postgres 5433、pgAdmin 5050 |

### 接続文字列

```bash
CONNECTION_STRINGS=oracle://hr:<パスワード>@host.docker.internal:1521/freepdb1
```

Oracle はホスト側（別のコンテナ）で動いているので、`docker-compose.yml` のバックエンドと取り込みサービスに `extra_hosts: host.docker.internal:host-gateway` を足しています。

### 埋め込みの次元

上流のベクトル DB の既定の次元は 2048（NVIDIA の埋め込みモデル向け）です。`bge-m3` は 1024 次元なので、`auto_ontology/vdb/postgres.py` で既定を環境変数 `EMBED_VECTOR_SIZE`（既定 1024）から読むように変えています。埋め込みモデルを変えるときは、次元も合わせる必要があります（NVIDIA の `nemotron-3.5-embed-1b` なら `EMBED_VECTOR_SIZE=2048`）。

## A.2　スクリーンショットの撮り方

本書を読み進めるのに、この節の手順は要りません。画面がどう撮られたかを記録しておくものです。画像は、本書のリポジトリの `tools/` にあるスクリプトで撮影しました。B5 判の本に載せることを前提にしています。

| 項目 | 値 |
|---|---|
| ブラウザ | Playwright + Google Chrome（ヘッドレス、`--lang=ja-JP`） |
| 画面サイズ | 1280 × 800（CSS ピクセル）、デバイスピクセル比 2 |
| 切り出し | 要素の位置から計算（固定の座標は使わない）。詳細の画像は幅 900 CSS px 前後 → 出力 1,800 px 前後 |
| 印刷時の解像度 | 本文幅 148 mm に 1,800 px → 約 300 dpi |
| 注記 | 赤い枠・番号・ラベル、背景を暗くする（`tools/annotate.py`、Noto Sans CJK JP Bold） |
| 探索グラフ | WebGL を使うので、`--use-angle=swiftshader` でソフトウェア描画 |

```bash
# 管理者のメールとパスワードを環境変数で渡して、章ごとに撮影する
AO_EMAIL=... AO_PASSWORD=... uv run --with playwright --with pillow python tools/shoot.py ch04 ch06
```

撮影の手順は `tools/chapters.py` に章ごとの関数として書かれています。画面が変わったら、撮り直すだけで画像がそろいます。

## A.3　上流に加えた変更

表のパスは、本書のリポジトリの `auto-ontology/` からの相対です。変更したファイルの全体は `auto-ontology/LOCAL_CHANGES.md` にあります。上流の Auto Ontology の画面は英語で、LLM が書く用語名・説明・回答も、データに合わせて英語になります。本書では、日本語で学べるように次の変更を加えています。これらは上流にはありません（2026 年 12 月時点）。

### 画面の多言語化（フロントエンド）

| 変更 | 内容 |
|---|---|
| `frontend/common/i18n/` | 翻訳の辞書（日本語・中国語・英語）と、`<Tx>` コンポーネント、ロケールの保存 |
| 各画面 | 表示文字列を `<Tx>` や翻訳関数に置き換え（約 100 ファイル） |
| 設定 → 言語 | 画面の言語を選ぶページ。選んだ言語は、生成の言語（`semantic_language`）としてバックエンドにも保存 |
| `frontend/common/date.ts` | 日本語では日付を `YYYY/MM/DD` で表示 |
| 件数の表示 | 「1-1 out of 1」を 1 つの文として訳せるように修正（「1 件中 1〜1 件」） |

### 生成の言語（バックエンド）

| 変更 | 内容 |
|---|---|
| `auto_ontology/utils/response_language.py`（新規） | `language_directive()`：プロンプトの末尾に「出力言語：自然言語の文はすべて日本語で。物理名・SQL・値はそのまま」と付ける（第 9 章に全文） |
| セマンティックコンパイル | 用語の命名・カラムの説明・SQL 属性・ブリッジ表のプロンプトに出力言語を付ける。言語は設定の `semantic_language` から読む |
| チャット | エージェント・回答の書き直し・グラフの説明に、画面の言語で出力言語を付ける。処理中の表示（「データを検索して SQL を作成中」）も訳す |

### 用語と表示名の修正

| 変更 | 理由 |
|---|---|
| `term_extractor._SYSTEM` にルール 6「すべての用語に説明を付ける」を追加。`auto_ontology/semantic/models.py` の説明フィールドの記述も合わせて修正 | 説明が空の用語ができることがあった |
| `term_extractor._normalize_label`：記号で区切った表示名（「州・県」「都道府県/州」）は、記号を空白にして言葉を残す | 上流では形の検査に落ち、物理名から作った `stateProvince` に戻っていた（第 8 章） |

### 状態の表示

| 変更 | 理由 |
|---|---|
| `/semantic/status` の `running` が、リセット中と開始待ちのパスも含むように | リセットの直後、まだ再構築が始まっていないのに「準備ができました」と表示されていた |

## A.4　カタログの説明はリセットで消えない

第 4 章と第 8 章で触れたとおり、カラムの説明はカタログ側（`catalog_column.description`）に保存され、セマンティックレイヤーのリセットでは消えません。説明が書かれるのは「説明がまだない列」だけです。

本書の環境では、最初のコンパイルを英語で動かしたため、日本語に切り替えてリセットしても、カラムの説明だけが英語のまま残りました。次の手順で書き直させています。

```sql
-- 1. 念のため控えを取る（id と description）
\copy (select id, description from public.catalog_column) to 'catalog_column_desc_backup.csv' csv header

-- 2. 認定していない、英語だけの説明を空に戻す
update public.catalog_column
set    description = null
where  description ~ '[A-Za-z]{4}'
and    description !~ '[ぁ-んァ-ン一-龥]'
and    not description_certified;
```

そのうえで、「設定」の「設定」で「セマンティックレイヤーをリセット」を押します。

> **注意　人が書いた説明と認定した説明は消さない**
>
> 人が書いた説明や、認定した説明（`description_certified`）は消さないでください。上の SQL は、認定していないものだけを対象にしています。本番で行う前に、必ず控えを取ってください。

## A.5　本書で作成したもの

本書の手順で、Auto Ontology の中に次のものを作りました。不要なら画面から削除してください。

| 種類 | 名前 | 章 |
|---|---|---|
| 用語集の定義 | 高給与者 | 第 13 章 |
| カスタムプロンプト | 従業員を数えるときは、部門に所属していない従業員…も「未所属」として… | 第 13 章 |
| 認定 | 従業員 › 基本給 を「認定済み」に | 第 14 章 |
| タグ | 人事コア | 第 14 章 |
| カスタム分析 | 部門別の人件費 | 第 15 章 |
| チャットの会話 | 第 10 章・第 13 章の質問 | 第 10・13 章 |
