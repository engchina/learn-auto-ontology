// SPDX-FileCopyrightText: Copyright (c) 2026 engchina
// SPDX-License-Identifier: Apache-2.0

'use client';

import { Fragment, useEffect, useSyncExternalStore, type ReactNode } from 'react';
import { DEFAULT_LOCALE, type Locale, getStoredLocale, subscribeLocale } from './locale';
import { translatePhrase } from './phrase';
import { startDomTranslation } from './domTranslate';
import { en, type Messages } from './messages/en';
import ja from './messages/ja';
import zh from './messages/zh';

const MESSAGES: Record<Locale, Messages> = { en, ja, zh };

/** Dot-separated path into the catalog, e.g. `nav.chat` or `management.flags.pii_detection_enabled.name`. */
export type MessageKey<T = Messages> = {
	[K in keyof T & string]: T[K] extends Record<string, unknown> ? `${K}.${MessageKey<T[K]>}` : K;
}[keyof T & string];

type Translate = (key: MessageKey, params?: Record<string, string | number>) => string;

const lookup = (node: unknown, key: string): string | undefined => {
	let current: unknown = node;
	for (const part of key.split('.')) {
		if (current === null || typeof current !== 'object') return undefined;
		current = (current as Record<string, unknown>)[part];
	}
	return typeof current === 'string' ? current : undefined;
};

const translate = (
	locale: Locale,
	key: string,
	params?: Record<string, string | number>,
): string => {
	const raw = lookup(MESSAGES[locale], key) ?? lookup(MESSAGES[DEFAULT_LOCALE], key) ?? key;
	if (!params) return raw;
	return raw.replace(/\{(\w+)\}/g, (match, name: string) =>
		Object.hasOwn(params, name) ? String(params[name]) : match,
	);
};

/** Current UI locale. SSR renders the default; the stored choice applies on the client. */
export const useLocale = (): Locale =>
	useSyncExternalStore(subscribeLocale, getStoredLocale, () => DEFAULT_LOCALE);

/** Translates a catalog key; unknown keys fall back to English, then to the key itself. */
export const useT = (): Translate => {
	const locale = useLocale();
	return (key, params) => translate(locale, key, params);
};

/**
 * Client component that keeps `document.documentElement.lang` in step with the
 * chosen locale and translates catalog phrases anywhere in the page (see
 * `domTranslate`). Mount once near the root; the hooks above work without it.
 */
export const I18nProvider = ({ children }: { children: React.ReactNode }) => {
	const locale = useLocale();
	useEffect(() => {
		document.documentElement.lang = locale;
		// Runs after hydration, so React never sees translated server markup.
		return startDomTranslation(locale);
	}, [locale]);
	return <>{children}</>;
};

/** Pass-through translation of a plain string, for shared primitives. */
export const useTx = (): ((text: string) => string) => {
	const locale = useLocale();
	return (text: string) => translatePhrase(locale, text);
};

/** Translates a plain string outside React (e.g. plain heading helpers). */
export const translateCurrent = (text: string): string =>
	translatePhrase(getStoredLocale() ?? DEFAULT_LOCALE, text);

/** Renders a plain string through the phrase catalog; unknown text passes through. */
export const Tx = ({ text }: { text: string }) => {
	const translate = useTx();
	return <>{translate(text)}</>;
};

/** Translates every plain-string leaf inside a ReactNode tree (e.g. button labels next to an icon). */
export const translateNode = (node: ReactNode, tx: (text: string) => string): ReactNode => {
	if (typeof node === 'string') return tx(node);
	if (Array.isArray(node)) {
		return node.map((child, index) => (
			<Fragment key={index}>{translateNode(child, tx)}</Fragment>
		));
	}
	return node;
};

export { LOCALES, LOCALE_OPTIONS, type Locale } from './locale';
