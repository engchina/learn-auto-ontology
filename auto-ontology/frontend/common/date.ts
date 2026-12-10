// SPDX-FileCopyrightText: Copyright (c) 2024-2026, NVIDIA CORPORATION & AFFILIATES.
// All rights reserved.
// SPDX-License-Identifier: Apache-2.0

import dayjs from 'dayjs';

import { getStoredLocale } from '@/common/i18n/locale';

export type DateInput = string | number | Date;

/**
 * Formats a date. English month names (`MMM`, `MMMM`) mean nothing in the
 * Japanese and Chinese UI, so there the date is written numerically instead,
 * keeping the time when the format has one.
 */
export const formatDate = (value: DateInput, format = 'MMM DD YYYY'): string => {
	const date = dayjs(value);
	if (format.includes('MMM') && getStoredLocale() !== 'en') {
		return date.format(format.includes('HH') ? 'YYYY/MM/DD HH:mm' : 'YYYY/MM/DD');
	}
	return date.format(format);
};
