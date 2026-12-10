// SPDX-FileCopyrightText: Copyright (c) 2026 engchina
// SPDX-License-Identifier: Apache-2.0

import type { Locale } from './locale';
import { translatePhrase } from './phrase';

// ponytail: a DOM pass, not a key per call site. UI strings reach the page
// through constants, toasts, props and server messages that never meet `t()`;
// this translates every text node and labelling attribute that exactly matches
// a catalog phrase, wherever it came from. Data that happens to equal a catalog
// phrase is translated too — mark such containers `translate="no"`.
const ATTRIBUTES = ['placeholder', 'title', 'aria-label', 'alt'] as const;
const SKIP = 'script,style,code,pre,textarea,[contenteditable="true"],[translate="no"]';

/** English source and the text last written, so a switch back restores the source. */
type Memo = { source: string; shown: string };
const textMemo = new WeakMap<Node, Memo>();
const attrMemo = new WeakMap<Element, Map<string, Memo>>();

const translateValue = (locale: Locale, value: string, memo: Memo | undefined) => {
	// React rewrote the node since we touched it: the new value is the source.
	const source = memo && memo.shown === value ? memo.source : value;
	const trimmed = source.trim();
	if (!trimmed) return { source, shown: source };
	const translated = translatePhrase(locale, trimmed);
	if (translated === trimmed) return { source, shown: source };
	return { source, shown: source.replace(trimmed, () => translated) };
};

const skipped = (el: Element | null) => !el || el.closest(SKIP) !== null;

const translateText = (locale: Locale, node: Text) => {
	if (skipped(node.parentElement)) return;
	const value = node.nodeValue ?? '';
	const next = translateValue(locale, value, textMemo.get(node));
	textMemo.set(node, next);
	if (next.shown !== value) node.nodeValue = next.shown;
};

const translateAttributes = (locale: Locale, el: Element) => {
	// A textarea's or code block's own placeholder/title is UI; only an
	// explicit opt-out keeps an element's attributes untouched.
	if (el.closest('[translate="no"]')) return;
	for (const name of ATTRIBUTES) {
		const value = el.getAttribute(name);
		if (value === null) continue;
		let memos = attrMemo.get(el);
		if (!memos) attrMemo.set(el, (memos = new Map()));
		const next = translateValue(locale, value, memos.get(name));
		memos.set(name, next);
		if (next.shown !== value) el.setAttribute(name, next.shown);
	}
	// Button-like inputs show their value as the label.
	if (el instanceof HTMLInputElement && ['button', 'submit', 'reset'].includes(el.type)) {
		const value = el.value;
		const next = translateValue(locale, value, textMemo.get(el));
		textMemo.set(el, next);
		if (next.shown !== value) el.value = next.shown;
	}
};

const translateTree = (locale: Locale, root: Node) => {
	if (root.nodeType === Node.TEXT_NODE) return translateText(locale, root as Text);
	if (root.nodeType !== Node.ELEMENT_NODE) return;
	translateAttributes(locale, root as Element);
	const walker = document.createTreeWalker(root, NodeFilter.SHOW_ELEMENT | NodeFilter.SHOW_TEXT);
	for (let node = walker.nextNode(); node; node = walker.nextNode()) {
		if (node.nodeType === Node.TEXT_NODE) translateText(locale, node as Text);
		else translateAttributes(locale, node as Element);
	}
};

/** Translates the document now and on every change until the returned stop is called. */
export const startDomTranslation = (locale: Locale): (() => void) => {
	const root = document.body;
	const observer = new MutationObserver((records) => {
		// Our own writes come back as records; the memo makes them no-ops.
		for (const record of records) {
			if (record.type === 'characterData') translateTree(locale, record.target);
			else if (record.type === 'attributes')
				translateAttributes(locale, record.target as Element);
			else record.addedNodes.forEach((node) => translateTree(locale, node));
		}
	});
	translateTree(locale, root);
	observer.observe(root, {
		subtree: true,
		childList: true,
		characterData: true,
		attributes: true,
		attributeFilter: [...ATTRIBUTES],
	});
	return () => observer.disconnect();
};
