// SPDX-FileCopyrightText: Copyright (c) 2026 engchina
// SPDX-License-Identifier: Apache-2.0

import type { Locale } from './locale';
import { en, type Messages } from './messages/en';
import ja from './messages/ja';
import zh from './messages/zh';

type Node = Record<string, unknown>;

/** Collects en-leaf → translated-leaf pairs by walking both trees in parallel. */
const collect = (source: unknown, target: unknown, out: Map<string, string>) => {
	if (typeof source === 'string') {
		if (typeof target === 'string') out.set(source, target);
		return;
	}
	if (source && target && typeof source === 'object' && typeof target === 'object') {
		for (const key of Object.keys(source as Node)) {
			collect((source as Node)[key], (target as Node)[key], out);
		}
	}
};

const catalogs: Record<Locale, Messages> = { en, ja, zh };
const cache = new Map<Locale, Map<string, string>>();

const phraseMap = (locale: Locale): Map<string, string> => {
	let map = cache.get(locale);
	if (!map) {
		map = new Map<string, string>();
		if (locale !== 'en') collect(en, catalogs[locale], map);
		cache.set(locale, map);
	}
	return map;
};

type Pattern = { regex: RegExp; names: string[]; target: string };
const patternCache = new Map<Locale, Pattern[]>();

const escapeRegex = (text: string) => text.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');

/**
 * Catalog phrases with `{name}` slots (from template literals such as
 * `Search ${mode} Analyses…`), as anchored regexes. Longest literal text
 * first, so the most specific pattern wins.
 */
const patterns = (locale: Locale): Pattern[] => {
	let list = patternCache.get(locale);
	if (!list) {
		list = [];
		for (const [source, target] of phraseMap(locale)) {
			const names = [...source.matchAll(/\{(\w+)\}/g)].map((m) => m[1]);
			if (names.length === 0) continue;
			const body = source
				.split(/\{\w+\}/)
				.map(escapeRegex)
				.join('(.+?)');
			list.push({ regex: new RegExp(`^${body}$`), names, target });
		}
		const literal = (p: Pattern) => p.regex.source.replace(/\(\.\+\?\)/g, '').length;
		list.sort((a, b) => literal(b) - literal(a));
		patternCache.set(locale, list);
	}
	return list;
};

const matchPattern = (locale: Locale, text: string): string | undefined => {
	const map = phraseMap(locale);
	for (const { regex, names, target } of patterns(locale)) {
		const match = regex.exec(text);
		if (!match) continue;
		// Slot values are data, except a known phrase such as a mode label.
		return target.replace(/\{(\w+)\}/g, (slot, name: string) => {
			const index = names.indexOf(name);
			if (index < 0) return slot;
			const value = match[index + 1];
			return map.get(value) ?? value;
		});
	}
	return undefined;
};

/**
 * Pass-through translation for plain-string UI text rendered by shared
 * primitives (Text, Button, …) and the DOM pass. Exact catalog phrases are
 * translated first, then phrases with `{name}` slots; data values and unknown
 * phrases pass through untouched, so partial coverage degrades to English.
 */
export const translatePhrase = (locale: Locale, text: string): string => {
	const found = phraseMap(locale).get(text) ?? matchPattern(locale, text);
	if (found !== undefined) return found;
	// A label written as `Name:` next to its value matches the bare `Name`.
	const label = /^(.+?)\s*[:：]$/.exec(text);
	if (label) {
		const translated = phraseMap(locale).get(label[1]);
		if (translated !== undefined) return `${translated}${locale === 'en' ? ':' : '：'}`;
	}
	return text;
};
