// SPDX-FileCopyrightText: Copyright (c) 2026 engchina
// SPDX-License-Identifier: Apache-2.0

export const LOCALES = ['en', 'ja', 'zh'] as const;

export type Locale = (typeof LOCALES)[number];

export const DEFAULT_LOCALE: Locale = 'en';

export const LOCALE_STORAGE_KEY = 'ao-locale';

/** Display names, kept in each locale's own script so readers recognise them. */
export const LOCALE_OPTIONS: ReadonlyArray<{ value: Locale; label: string; english: string }> = [
	{ value: 'en', label: 'English', english: 'English' },
	{ value: 'ja', label: '日本語', english: 'Japanese' },
	{ value: 'zh', label: '简体中文', english: 'Chinese (Simplified)' },
];

export const isLocale = (v: unknown): v is Locale =>
	typeof v === 'string' && (LOCALES as readonly string[]).includes(v);

/** First browser language we ship a catalog for, else the default. */
const detectBrowserLocale = (): Locale => {
	try {
		const pref = window.navigator?.language ?? '';
		if (pref.toLowerCase().startsWith('ja')) return 'ja';
		if (pref.toLowerCase().startsWith('zh')) return 'zh';
	} catch {
		// No window (SSR) or no navigator; fall through to the default.
	}
	return DEFAULT_LOCALE;
};

// Kept in memory as well, so a choice still holds when storage is unavailable.
let memoryLocale: Locale | null = null;

export const getStoredLocale = (): Locale => {
	if (memoryLocale) return memoryLocale;
	try {
		const v = window.localStorage?.getItem(LOCALE_STORAGE_KEY);
		return isLocale(v) ? v : detectBrowserLocale();
	} catch {
		return detectBrowserLocale();
	}
};

export const setStoredLocale = (locale: Locale) => {
	memoryLocale = locale;
	try {
		window.localStorage.setItem(LOCALE_STORAGE_KEY, locale);
	} catch {
		// Storage unavailable; the in-memory value still applies this session.
	}
	notify();
};

const listeners = new Set<() => void>();

const notify = () => listeners.forEach((l) => l());

export const subscribeLocale = (onChange: () => void) => {
	listeners.add(onChange);
	return () => {
		listeners.delete(onChange);
	};
};
