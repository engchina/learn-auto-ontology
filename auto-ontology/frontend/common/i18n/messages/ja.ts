// SPDX-FileCopyrightText: Copyright (c) 2026 engchina
// SPDX-License-Identifier: Apache-2.0

import type { Messages } from './en';
import uiJa from './ui.ja';

const ja: Messages = {
	nav: {
		chat: 'チャット',
		discovery: 'ディスカバリ',
		glossary: '用語集',
		analysis: '分析',
		exploration: 'エクスプロレーション',
		data: 'データ',
		analytics: 'アナリティクス',
		settings: '設定',
	},
	settingsNav: {
		sectionSystem: 'システム設定',
		sectionSettings: '設定',
		sectionManagement: 'マネージメント',
		connections: 'コネクション',
		semanticInput: 'セマンティック入力',
		configuration: '設定',
		themes: 'テーマ',
		tags: 'タグ',
		rules: 'ルール',
		language: '言語',
		profile: 'マイプロフィール',
		users: 'ユーザー',
		groups: 'グループ',
		sso: 'シングルサインオン',
		importExport: 'インポート / エクスポート',
	},
	language: {
		title: '言語',
		hint: 'インターフェースの表示言語を選択します。選択はこのブラウザに保存されます。',
		saved: '言語を更新しました。',
		semanticSaved:
			'セマンティック構築も、今後は用語名と説明をこの言語で生成します。既存の用語に反映するには、設定でセマンティックレイヤーをリセットしてください。',
	},
	userMenu: {
		themeLight: 'ライト',
		themeDark: 'ダーク',
		themeDevice: 'デフォルト',
		signOut: 'ログアウト',
		signingOut: 'ログアウト中…',
	},
	management: {
		title: '設定',
		pageHint:
			'インスタンス全体で機能のオン／オフを切り替えます。変更は即時保存され、デプロイ環境やデフォルト値より優先されます。',
		compilationHint:
			'有効にすると、取り込みサービスは起動時に接続済みデータベースすべてのセマンティックレイヤーをコンパイルし、以後 24 時間ごとに実行します。有効化すると即時のコンパイルもトリガーされます。',
		semanticCompilation: 'セマンティックコンパイル',
		enableSemanticCompilation: 'セマンティックコンパイルを有効化',
		compilationRunning: '24 時間スケジュールで実行中です。',
		compilationOff: '現在はオフです。',
		agent: 'エージェント',
		lastAttempt: '最終試行：{date}',
		lastCompilation: '最終セマンティックコンパイル：{date}',
		sqlTimeoutDesc:
			'エージェントが生成したクエリがキャンセルされるまで実行できる秒数（{min}〜{max}、デフォルト {default}）',
		confirmResetMessage: 'セマンティックレイヤーを削除し、再構築がトリガーされます。',
		groups: {
			catalogIngest: 'カタログ取り込み',
			semanticLayer: 'セマンティックレイヤー',
			retrieval: 'リトリーバル',
		},
		toastEnabled: '{name} を有効化しました。',
		toastDisabled: '{name} を無効化しました。',
		updateFailed: '{name} の更新に失敗しました。もう一度お試しください。',
		flags: {
			data_profiling_enabled: {
				name: 'データプロファイリング',
				description: '各列の一意性と一意比率を記録します。',
			},
			columns_sample_values_enabled: {
				name: '列のサンプル値',
				description:
					'説明や列挙型に近いフィールドのために、列ごとのサンプル値を取得します。',
			},
			distinct_value_probing_enabled: {
				name: '列のユニーク値',
				description:
					'列挙型に近いフィールドを検出するため、列ごとのユニーク値集合を取得します。',
			},
			description_generation_enabled: {
				name: '説明の生成',
				description: 'LLM がテーブルと列の説明を書きます。',
			},
			date_time_format_detection_enabled: {
				name: '日時フィールド - 日付形式',
				description: '日時列を検出し、保存形式を推論します。',
			},
			pii_detection_enabled: {
				name: 'PII 検出',
				description:
					'ルール優先で列を PII として分類し、LLM をフォールバックに使用します。',
			},
			table_sql_attributes_enabled: {
				name: 'SQL 属性 - テーブル集計',
				description: 'テーブルフィールドの数をオントロジーレベルの共通集計にまとめます。',
			},
			sql_attributes_from_history_enabled: {
				name: 'SQL 履歴に基づく SQL 属性',
				description: 'ユーザーの SQL 履歴から SQL 属性を構築します。',
			},
			junction_tables_enabled: {
				name: 'ジャンクションテーブルの識別',
				description: '多対多のジャンクションテーブルを検出します。',
			},
			bridge_tables_enabled: {
				name: 'ブリッジテーブルの SQL 属性',
				description: '2 つの外部キー列を持つテーブルの SQL 属性を構築します。',
			},
			term_families_enabled: {
				name: '用語ファミリー',
				description: '共通の構造で用語をグループ化します。',
			},
			semantic_fk_validation_enabled: {
				name: 'セマンティック外部キー関係の検証',
				description:
					'推論された外部キーを保存する前にウェアハウスへクエリで確認します。キー列の値プローブと結合チェックを行います。',
			},
			custom_analysis_enabled: {
				name: 'カスタム分析',
				description: 'テーブルを横断する SQL スニペット。',
			},
			semantic_compilation_enabled: {
				name: 'セマンティックコンパイル',
				description: 'セマンティックコンパイルを実行するかのマスタスイッチ。',
			},
			visualization_enabled: {
				name: 'クエリ結果の可視化',
				description: 'SQL 結果のグラフ、指標、テーブルビュー。',
			},
			kumo_prediction_enabled: {
				name: 'Kumo 予測',
				description: 'KumoRFM による予測質問。',
			},
			conversation_verify_enabled: {
				name: '会話メモリを検証',
				description:
					'過去の会話から構築したメモリを元のターンと照合します。ビルドは遅くなります。',
			},
		},
	},
	ui: uiJa,
};

export default ja;
