# 人事データで学ぶ NVIDIA Auto Ontology

[NVIDIA Auto Ontology](https://github.com/NVIDIA/auto-ontology) は、既存のデータベースのスキーマやメタデータから **オントロジー**（ビジネス用語・カラムの意味・テーブルのつながり・指標の定義）の下書きを自動で作り、それを使って AI エージェントが自然言語の質問に SQL で答えるためのオープンソースのライブラリです。

本書では、Oracle Database の HR サンプルスキーマ（従業員・部門・職種・拠点など 7 つの表と 1 つのビュー）をつないだ Auto Ontology を、手元の Docker Compose で実際に動かします。画面を一つずつ操作しながら、オントロジーがどう作られ、エージェントがそれをどう使って答えるのかを、操作から内部のしくみへと順に学びます。

[第 1 章から始める](course/01-basics/ch01.md)　｜　[書籍版 PDF（B5 判）](book/learn-auto-ontology-ja.pdf)

## はじめに

人事部には、部門ごとの人件費や、ある従業員の前の職種といった数字の問い合わせが毎日のように届きます。データ活用の担当者は、そのたびに SQL を書いて答えてきましたが、それでは追いつきません。人事企画課の森課長から、人事の言葉で聞けば正しい SQL で答えてくれる仕組みを作れないかと頼まれ、担当者は Auto Ontology を手元の Oracle HR スキーマで試すことにしました。本書の各章は、この試みを順にたどります。

本書を書いたきっかけは、著者自身が Auto Ontology を学ぼうとしたことです。公式の README とドキュメントは英語で、画面も英語です。そこで本書は、環境の用意から、オントロジーの生成、質問、人による手直し、外部との接続までを順に並べ、実際の画面を見ながら全体を学べる構成にしました。手を動かして一つずつ確かめながら、読者の皆さんがより効率よく学べることを目指しています。

本書の手順は、著者の設計と指示のもとで生成 AI が実機を操作し、画面を撮影しながら作成しました。結果は実機で確かめたものだけを載せ、内容は著者が確認しています。試していない手順には、その旨を書いています。

## 本書の使い方

本書は、データベースに自然言語で質問できる仕組みを自分の手で動かして理解したい方に向けて書いています。前提にするのは、SQL の `SELECT` と結合、集計が読めること、コマンドラインで Docker と git のコマンドを実行できることの 2 つです。オントロジーや AI エージェントの予備知識は要りません。モデルは外部の API を呼んで使うので、利用するサービスによっては料金がかかります。

本書は 4 部に分かれています。第 1 部で環境を起動し、画面の歩き方とデータの取り込みを押さえます。第 2 部でオントロジー（セマンティックレイヤー）を自動生成し、その中身を画面とコードの両方から読みます。第 3 部ではチャットに質問し、答えが作られる仕組み（ReAct エージェントとプロンプト）を読みます。第 4 部では、人が確認して育て（編集・認定・タグ）、外のツールとつなぎます（API・MCP）。

第 8・9・11・12 章では、コードとプロンプトを読みます。ソースコードとプロンプトを抜き出し、処理の要点を解説します。本書では、NVIDIA が公開している元の Auto Ontology を「上流」と呼びます。引用は、上流の [NVIDIA/auto-ontology のコミット `7070611`](https://github.com/NVIDIA/auto-ontology/tree/70706112b7b5fee7df449798a913c152c63307eb) のものです。

図の赤い枠と番号は、本書で書き加えた注目箇所で、本文の番号と対応しています。画面は 2026 年 12 月に、本書の環境（[付録 A](course/appendix/a-environment.md)）で実際に操作して撮影しました。メニュー名には、必要なところだけ上流の英語名を（ ）で併記しています。

## 本書の環境を作る

本書で動かす Auto Ontology は、上流の [NVIDIA/auto-ontology](https://github.com/NVIDIA/auto-ontology) そのものではなく、GitHub で公開している本書のリポジトリ [engchina/learn-auto-ontology](https://github.com/engchina/learn-auto-ontology) の [`auto-ontology/`](auto-ontology/) に同梱した改変版です。上流のコミット `7070611` を元に、画面の日本語化、生成する文章の言語設定、用語の表示名の修正、本書の環境向けのポート番号と埋め込みの次元を加えています。変更したファイルの一覧は [`auto-ontology/LOCAL_CHANGES.md`](auto-ontology/LOCAL_CHANGES.md) に、理由は[付録 A](course/appendix/a-environment.md) にあります。上流をそのまま使うと、画面も生成される文章も英語になり、本書の図と食い違います。

用意するものは、Docker（Compose v2）と git が動くマシン、接続先の Oracle Database、モデルの API キーです。接続先の用意（Oracle Database Free と HR サンプルスキーマ）と、`.env` に書く値（モデルのエンドポイントと API キー、接続先の DB、管理者のアカウント）は、[第 2 章](course/01-basics/ch02.md)で説明します。Auto Ontology の取得と起動は、次のコマンドで行います。

```bash
git clone https://github.com/engchina/learn-auto-ontology.git
cd learn-auto-ontology/auto-ontology
cp .env.example .env        # 値を書き込む。.env はコミットしない
docker compose up -d --build
```

起動したら `http://localhost:3100` を開きます。ポートは Web アプリが 3100、バックエンドが 3101、取り込みサービスが 3102 です。

## 目次

### 第 1 部　Auto Ontology をはじめる

| 章 | タイトル | 主な内容 |
|---|---|---|
| 01 | [Auto Ontology は何を解決するのか](course/01-basics/ch01.md) | オントロジーが答える問い、全体の構成、作る流れと答える流れ |
| 02 | [起動してサインインする](course/01-basics/ch02.md) | Oracle Database Free と HR スキーマ、Docker Compose、`.env`、サービスとポート、サインイン、停止と再開 |
| 03 | [画面をひと回りする](course/01-basics/ch03.md) | 8 つのナビゲーション、全体検索、設定メニュー、言語 |
| 04 | [データベースをつなぎ、カタログを読む](course/01-basics/ch04.md) | 接続文字列、カタログ取り込み、データ画面、カラムの詳細 |

### 第 2 部　オントロジーを作る

| 章 | タイトル | 主な内容 |
|---|---|---|
| 05 | [セマンティックコンパイルを動かす](course/02-ontology/ch05.md) | 機能フラグ、コンパイルの有効化、状態、リセット |
| 06 | [ビジネス用語集を読む](course/02-ontology/ch06.md) | 用語（Term）、説明、同義語、エンティティ、カラム属性 |
| 07 | [探索グラフで関係をたどる](course/02-ontology/ch07.md) | セマンティック／データオブジェクト、関連エンティティ、属性カラム |
| 08 | [コンパイルの中身（1）テーブルごとの処理](course/02-ontology/ch08.md) | サンプリング、外部キー候補、カラムの説明、用語の命名（プロンプト） |
| 09 | [コンパイルの中身（2）テーブルをまたぐ処理](course/02-ontology/ch09.md) | セマンティック外部キー、値による確認、属性の説明、出力言語 |

### 第 3 部　質問して答えを得る

| 章 | タイトル | 主な内容 |
|---|---|---|
| 10 | [チャットで質問する](course/03-answer/ch10.md) | 質問、処理の段階、回答・SQL・結果、続けての質問、情報の質問 |
| 11 | [ReAct エージェントのしくみ](course/03-answer/ch11.md) | システムプロンプト、retrieve / run_sql / submit、ループと予算 |
| 12 | [答えを確かめる安全装置](course/03-answer/ch12.md) | 名前の検査、行の水増し検出、空の結果の検査、回答の書き直し |
| 13 | [セマンティック入力で答えを導く](course/03-answer/ch13.md) | 用語集の定義、カスタムプロンプト、効果の確認 |

### 第 4 部　育てて、つなぐ

| 章 | タイトル | 主な内容 |
|---|---|---|
| 14 | [人が確かめて育てる：編集・認定・タグ](course/04-operate/ch14.md) | 用語の編集、認定、SQL 属性、タグ、ルール、ゾーン |
| 15 | [分析とディスカバリー](course/04-operate/ch15.md) | カスタム SQL 分析、ディスカバリー検索、アナリティクス |
| 16 | [外につなぐ：入出力・API・MCP](course/04-operate/ch16.md) | Ossie 形式の入出力、API トークン、REST API、MCP サーバー |

### 付録

- [付録 A　本書の環境と、日本語化のために加えた変更](course/appendix/a-environment.md)

## リポジトリの構成

| パス | 内容 |
|---|---|
| `course/` | 本文（Markdown） |
| `images/` | 図版（実機のスクリーンショットに注目箇所を描き加えたもの。B5 判で 300dpi 以上） |
| `tools/shoot.py`, `tools/chapters.py` | 実機の画面を Playwright で撮影し、赤枠と番号を描く手順 |
| `tools/annotate.py` | スクリーンショットに赤枠・番号・吹き出しを描くツール |
| `tools/publish.py` | 本文と図版から B5 判の PDF を作るツール |
| `book/` | 書籍版 PDF |
| `zenn/` | Zenn 版のカバー画像と、それを作るスクリプト |
| `auto-ontology/` | 本書で動かす Auto Ontology（上流のコミット `7070611` の改変版。変更点は `LOCAL_CHANGES.md`） |

## ライセンス

本書の文章と図版は [MIT License](LICENSE) で公開します。`auto-ontology/` ディレクトリと、本文に引用した Auto Ontology のソースコードとプロンプトは NVIDIA Corporation の著作物を元にしたもので、[Apache License 2.0](auto-ontology/LICENSE) に従います。`auto-ontology/` に加えた変更は `auto-ontology/LOCAL_CHANGES.md` に記しています。
