// SPDX-FileCopyrightText: Copyright (c) 2026 engchina
// SPDX-License-Identifier: Apache-2.0

import { describe, expect, it } from 'vitest';
import { translatePhrase } from './phrase';

describe('translatePhrase', () => {
	it('translates exact phrases and leaves unknown text alone', () => {
		expect(translatePhrase('ja', 'Failed to load tags.')).toBe('タグを読み込めませんでした。');
		expect(translatePhrase('ja', 'customer_orders')).toBe('customer_orders');
		expect(translatePhrase('en', 'Failed to load tags.')).toBe('Failed to load tags.');
	});

	it('fills template phrases, keeping slot values as data', () => {
		expect(translatePhrase('ja', 'Search SQL Analyses…')).toBe('SQL 分析を検索…');
		expect(translatePhrase('zh', 'Actions for orders_db')).toBe('orders_db 的操作');
		expect(translatePhrase('ja', '1-10 out of 42')).toBe('42 件中 1〜10 件');
	});

	it('translates a `Label:` by its bare label', () => {
		expect(translatePhrase('ja', 'Attribute Columns:')).toBe(
			`${translatePhrase('ja', 'Attribute Columns')}：`,
		);
		expect(translatePhrase('ja', 'Attribute Columns:')).not.toContain('Attribute');
	});
});
