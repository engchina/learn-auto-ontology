// SPDX-FileCopyrightText: Copyright (c) 2026 engchina
// SPDX-License-Identifier: Apache-2.0

import type { Messages } from './en';
import uiZh from './ui.zh';

const zh: Messages = {
	nav: {
		chat: '聊天',
		discovery: '发现',
		glossary: '术语表',
		analysis: '解析',
		exploration: '探索',
		data: '数据',
		analytics: '分析',
		settings: '设置',
	},
	settingsNav: {
		sectionSystem: '系统配置',
		sectionSettings: '设置',
		sectionManagement: '管理',
		connections: '连接',
		semanticInput: '语义输入',
		configuration: '配置',
		themes: '主题',
		tags: '标签',
		rules: '规则',
		language: '语言',
		profile: '我的资料',
		users: '用户',
		groups: '组',
		sso: '单点登录',
		importExport: '导入 / 导出',
	},
	language: {
		title: '语言',
		hint: '选择界面显示语言。选择会保存在此浏览器中。',
		saved: '语言已更新。',
		semanticSaved:
			'语义构建今后也会用此语言生成术语名称和描述。如需更新现有术语，请在设置中重置语义层。',
	},
	userMenu: {
		themeLight: '浅色',
		themeDark: '深色',
		themeDevice: '默认',
		signOut: '退出登录',
		signingOut: '退出中…',
	},
	management: {
		title: '配置',
		pageHint: '为整个实例打开或关闭功能。更改会立即保存，并覆盖部署环境和默认值。',
		compilationHint:
			'启用后，摄入服务会在启动时为每个已连接的数据库编译语义层，并每 24 小时执行一次。启用时也会立即触发一次编译。',
		semanticCompilation: '语义编译',
		enableSemanticCompilation: '启用语义编译',
		compilationRunning: '正在按 24 小时计划运行。',
		compilationOff: '当前已关闭。',
		agent: '代理',
		lastAttempt: '上次尝试：{date}',
		lastCompilation: '上次语义编译：{date}',
		sqlTimeoutDesc: '代理生成的查询在被取消前可运行的秒数（{min}–{max}，默认 {default}）',
		confirmResetMessage: '将删除语义层并触发重建。',
		groups: {
			catalogIngest: '目录摄入',
			semanticLayer: '语义层',
			retrieval: '检索',
		},
		toastEnabled: '已启用{name}。',
		toastDisabled: '已禁用{name}。',
		updateFailed: '更新{name}失败，请重试。',
		flags: {
			data_profiling_enabled: {
				name: '数据剖析',
				description: '记录每列的唯一性及唯一比率。',
			},
			columns_sample_values_enabled: {
				name: '列采样值',
				description: '为描述和枚举类字段采集每列的样本值。',
			},
			distinct_value_probing_enabled: {
				name: '列唯一值',
				description: '采集每列的唯一值集合以检测枚举类字段。',
			},
			description_generation_enabled: {
				name: '描述生成',
				description: '由 LLM 为表和列编写描述。',
			},
			date_time_format_detection_enabled: {
				name: '日期时间字段 - 日期格式',
				description: '检测日期/时间列并推断其存储格式。',
			},
			pii_detection_enabled: {
				name: 'PII 检测',
				description: '规则优先将列分类为 PII，LLM 作为兜底。',
			},
			table_sql_attributes_enabled: {
				name: 'SQL 属性 - 表聚合',
				description: '将表字段公式汇总为本体层通用聚合。',
			},
			sql_attributes_from_history_enabled: {
				name: '基于 SQL 历史的 SQL 属性',
				description: '从用户的 SQL 历史构建 SQL 属性。',
			},
			junction_tables_enabled: {
				name: '连接表识别',
				description: '检测多对多连接表。',
			},
			bridge_tables_enabled: {
				name: '桥接表的 SQL 属性',
				description: '为含两个外键列的表构建 SQL 属性。',
			},
			term_families_enabled: {
				name: '术语族',
				description: '按共同结构对术语分组。',
			},
			semantic_fk_validation_enabled: {
				name: '验证语义外键关系',
				description: '在存储推断外键前查询数仓确认：键列取值探针与连接检查。',
			},
			custom_analysis_enabled: {
				name: '自定义分析',
				description: '跨表的 SQL 片段。',
			},
			semantic_compilation_enabled: {
				name: '语义编译',
				description: '是否运行语义编译的总开关。',
			},
			visualization_enabled: {
				name: '查询结果可视化',
				description: 'SQL 结果的图表、指标和表格视图。',
			},
			kumo_prediction_enabled: {
				name: 'Kumo 预测',
				description: '通过 KumoRFM 进行预测性提问。',
			},
			conversation_verify_enabled: {
				name: '验证对话记忆',
				description: '将过往对话构建的记忆与原始轮次核对。构建更慢。',
			},
		},
	},
	ui: uiZh,
};

export default zh;
