// SPDX-FileCopyrightText: Copyright (c) 2026 engchina
// SPDX-License-Identifier: Apache-2.0

import { z } from 'zod';
import { LOCALES } from '@/common/i18n/locale';
import type { OpenApiRoute } from '@/types/openapi';

// Exported so route.ts enforces exactly what this spec advertises.
export const semanticLanguageBody = z.object({
	locale: z
		.enum(LOCALES)
		.describe('Language semantic compilation writes names and descriptions in.'),
});

export const openapi: OpenApiRoute = {
	get: {
		responses: {
			200: {
				description: 'The language semantic compilation writes in. `en` when unset.',
				schema: semanticLanguageBody,
			},
		},
	},
	put: {
		body: {
			description:
				'Applies from the next compilation pass; reset the layer to rewrite existing text.',
			schema: semanticLanguageBody,
		},
		responses: {
			200: { description: 'The stored language.', schema: semanticLanguageBody },
			400: { description: 'Body is not JSON, or `locale` is not a supported language.' },
		},
	},
};
