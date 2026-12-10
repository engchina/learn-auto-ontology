// SPDX-FileCopyrightText: Copyright (c) 2026 engchina
// SPDX-License-Identifier: Apache-2.0

'use client';

import { useEffect, useState } from 'react';
import { Text } from '@/common/Text';
import { TextVariant } from '@/enums/text';
import { LOCALE_OPTIONS, type Locale, useLocale, useT } from '@/common/i18n';
import { setStoredLocale } from '@/common/i18n/locale';
import { semanticLanguageApi } from '@/api/settings';

export const LanguageView = () => {
	const t = useT();
	const locale = useLocale();
	const [saved, setSaved] = useState(false);
	const [semanticSaved, setSemanticSaved] = useState(false);

	// Semantic compilation follows the chosen language. Only admins may change
	// it; for anyone else the request is refused and only the UI changes.
	const syncSemanticLanguage = (value: Locale) =>
		semanticLanguageApi
			.set(value)
			.then((res) => !res.error)
			.catch(() => false);

	// Opening this page also syncs it, so a language chosen before the setting
	// existed (or in another browser) reaches semantic compilation too.
	useEffect(() => {
		void syncSemanticLanguage(locale);
	}, [locale]);

	const choose = (value: Locale) => {
		if (value === locale) return;
		setStoredLocale(value);
		setSaved(true);
		setSemanticSaved(false);
		void syncSemanticLanguage(value).then(setSemanticSaved);
	};

	return (
		<div className="h-full overflow-auto p-10">
			<div className="mx-auto max-w-[900px]">
				<div className="mb-2">
					<Text as="h1" variant={TextVariant.PageTitle}>
						{t('language.title')}
					</Text>
					<p className="mt-2 text-sm text-secondary">{t('language.hint')}</p>
				</div>

				<div
					role="radiogroup"
					aria-label={t('language.title')}
					className="mt-6 flex max-w-[560px] flex-col gap-3"
				>
					{LOCALE_OPTIONS.map((option) => {
						const selected = locale === option.value;
						return (
							<label
								key={option.value}
								className={`flex cursor-pointer items-center justify-between rounded-lg border px-4 py-3 ${
									selected
										? 'border-[var(--color-action-selected)] bg-action-light-hover'
										: 'border-[#e9eaea] bg-white dark:border-[#2e2e33] dark:bg-[#18181b]'
								}`}
							>
								<span className="flex flex-col pr-4">
									<span className="text-sm font-semibold text-heading">
										{option.label}
									</span>
									<span className="text-xs text-secondary">{option.english}</span>
								</span>
								<input
									type="radio"
									name="ao-locale"
									value={option.value}
									checked={selected}
									onChange={() => choose(option.value)}
									className="size-4 shrink-0 cursor-pointer"
								/>
							</label>
						);
					})}
				</div>

				<p aria-live="polite" className="mt-4 text-xs text-secondary">
					{saved ? t('language.saved') : ''}
				</p>
				{semanticSaved && (
					<p className="mt-1 max-w-[560px] text-xs text-secondary">
						{t('language.semanticSaved')}
					</p>
				)}
			</div>
		</div>
	);
};
