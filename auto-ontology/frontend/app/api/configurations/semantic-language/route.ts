// SPDX-FileCopyrightText: Copyright (c) 2026 engchina
// SPDX-License-Identifier: Apache-2.0

import { NextResponse } from 'next/server';
import { getPrisma } from '@/lib/prisma';
import { SEMANTIC_LANGUAGE_KEY } from '@/lib/configurations';
import { DEFAULT_LOCALE, isLocale } from '@/common/i18n/locale';
import { withPermission } from '@/auth/with-auth';
import { semanticLanguageBody } from './openapi';

// Key/value in the `configurations` table. Semantic compilation reads the same
// key (see auto_ontology/infra/feature_flags.py) at the start of each pass and
// writes Term names and descriptions in this language.

// Report the language semantic compilation writes in.
export const GET = withPermission({ semanticCompilation: ['read'] })(async () => {
	const row = await getPrisma().configuration.findUnique({
		where: { key: SEMANTIC_LANGUAGE_KEY },
	});
	return NextResponse.json({ locale: isLocale(row?.value) ? row.value : DEFAULT_LOCALE });
});

// Set the language semantic compilation writes in (admin-only).
export const PUT = withPermission({ semanticCompilation: ['manage'] })(async (req) => {
	let raw: unknown;
	try {
		raw = await req.json();
	} catch {
		return NextResponse.json({ error: 'Body must be JSON.' }, { status: 400 });
	}
	const parsed = semanticLanguageBody.safeParse(raw);
	if (!parsed.success) {
		return NextResponse.json({ error: 'Unsupported language.' }, { status: 400 });
	}
	const value = parsed.data.locale;
	await getPrisma().configuration.upsert({
		where: { key: SEMANTIC_LANGUAGE_KEY },
		create: { key: SEMANTIC_LANGUAGE_KEY, value },
		update: { value },
	});
	return NextResponse.json({ locale: value });
});
