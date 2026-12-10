// SPDX-FileCopyrightText: Copyright (c) 2024-2026, NVIDIA CORPORATION & AFFILIATES.
// All rights reserved.
// SPDX-License-Identifier: Apache-2.0

'use client';

import { Button } from '@/common/Button';
import { ButtonTheme } from '@/enums/button';
import { type ReactNode, useEffect, useState } from 'react';
import { semanticCompilationApi } from '@/api/settings';
import { Icon, IconName } from '@/common/icons';
import { ConfirmModal } from '@/common/modal';
import { Spinner } from '@/common/Spinner';
import { Tx, useT, useLocale, type Locale } from '@/common/i18n';

const LOCALE_TAGS: Record<Locale, string> = { en: 'en-US', ja: 'ja-JP', zh: 'zh-CN' };

const STATUS_POLL_MS = 5000;

/**
 * What goes with the `semantic_compilation_enabled` toggle: whether a run is
 * going, when the last one finished or failed, and the Reset action. The toggle
 * itself is an ordinary flag owned by the Configuration form, passed in as
 * `children` and rendered between the status and Reset.
 */
export const SemanticCompilationPanel = ({
	enabled,
	statusNonce,
	hasDatabases,
	onMessage,
	onError,
	children,
}: {
	enabled: boolean;
	/** Incremented after an enable save completes, which is when status is current. */
	statusNonce: number;
	hasDatabases: boolean;
	onMessage: (message: string) => void;
	onError: (message: string) => void;
	children: ReactNode;
}) => {
	const t = useT();
	const locale = useLocale();
	const [confirmModalOpen, setConfirmModalOpen] = useState(false);
	const [running, setRunning] = useState(false);
	// Starts true so a built layer never flashes as empty before the first fetch.
	const [calculated, setCalculated] = useState(true);
	const [lastSuccessAt, setLastSuccessAt] = useState<string | null>(null);
	const [lastFailureAt, setLastFailureAt] = useState<string | null>(null);

	// Fetched on mount, then again after an enable save returns. The form bumps
	// `statusNonce` only then: the toggle itself flips earlier, and a fetch at
	// that moment would run before the compilation trigger exists.
	// While a pass (or a reset) runs, `pollNonce` re-fetches every few seconds
	// so the panel shows "ready" only once the backend says it is done.
	const [pollNonce, setPollNonce] = useState(0);
	useEffect(() => {
		let current = true;
		semanticCompilationApi
			.getStatus()
			.then((result) => {
				if (!current) return;
				setRunning(result.running);
				setCalculated(result.calculated);
				setLastSuccessAt(result.last_success_at);
				setLastFailureAt(result.last_failure_at);
			})
			.catch(() => {});
		return () => {
			current = false;
		};
	}, [statusNonce, pollNonce]);

	useEffect(() => {
		if (!running) return;
		const timer = window.setTimeout(() => setPollNonce((n) => n + 1), STATUS_POLL_MS);
		return () => window.clearTimeout(timer);
	}, [running, pollNonce]);

	// Only set when it's more recent than the last success (see history.py),
	// so a stale failure never outlives the run that fixed it.
	const failed = !running && lastFailureAt !== null;
	// A newly enabled instance that hasn't finished its first pass has no
	// history; showing "ready" with a "—" placeholder would be misleading.
	const hasHistory = running || lastSuccessAt !== null || lastFailureAt !== null;

	const handleReset = () => {
		setConfirmModalOpen(false);
		// The ingestion service deletes in the background and answers 202, so the
		// request only starts the reset. Nothing here depends on the response, so
		// it is left unawaited and only a failure to reach the API is surfaced.
		onMessage('Semantic layer reset started — it runs in the background.');
		// Shown as running at once; polling then follows the backend until done.
		setRunning(true);
		semanticCompilationApi
			.reset()
			.then(() => setPollNonce((n) => n + 1))
			.catch(() => {
				setRunning(false);
				onError('Failed to reset the semantic layer. Please try again.');
			});
	};

	if (!hasDatabases) {
		return (
			<div className="flex items-center rounded-lg border border-[#e9eaea] bg-white dark:border-[#2e2e33] dark:bg-[#18181b] px-4 py-3">
				<span className="text-sm font-semibold text-heading">
					<Tx text="Please connect any data source" />
				</span>
			</div>
		);
	}

	return (
		<div className="flex flex-col gap-3">
			{enabled && hasHistory && (
				<div className="flex items-center justify-between rounded-lg border border-[#e9eaea] bg-white dark:border-[#2e2e33] dark:bg-[#18181b] px-4 py-3">
					<div className="flex flex-col">
						<span className="text-sm font-semibold text-heading">
							{running && <Tx text="Semantic compilation is running" />}
							{!running && failed && <Tx text="Semantic compilation failed" />}
							{!running && !failed && !calculated && (
								<Tx text="The semantic layer is empty. Check that the data sources are reachable." />
							)}
							{!running && !failed && calculated && (
								<Tx text="Semantic compilation is ready" />
							)}
						</span>
						<span className="text-xs text-secondary">
							{failed && !running
								? t('management.lastAttempt', {
										date: new Date(lastFailureAt as string).toLocaleString(
											LOCALE_TAGS[locale],
										),
									})
								: t('management.lastCompilation', {
										date: lastSuccessAt
											? new Date(lastSuccessAt).toLocaleString(
													LOCALE_TAGS[locale],
												)
											: '—',
									})}
						</span>
					</div>
					{running ? (
						<span title="Semantic Compilation Is Running">
							<Spinner className="h-4 w-4 shrink-0 text-action-text" />
						</span>
					) : failed ? (
						<span
							className="flex h-4 w-4 shrink-0 items-center justify-center rounded-full bg-red-500/15 text-red-600 dark:text-red-400"
							title="Semantic Compilation Failed"
						>
							<Icon name={IconName.Close} className="h-6 w-6" />
						</span>
					) : (
						<span
							className="flex h-4 w-4 shrink-0 items-center justify-center rounded-full bg-action/15 text-action-text"
							title="Semantic Compilation Is Ready"
						>
							<Icon name={IconName.Check} className="h-6 w-6" />
						</span>
					)}
				</div>
			)}

			{children}

			{enabled && (
				<div className="flex items-center justify-between rounded-lg border border-[#e9eaea] bg-white dark:border-[#2e2e33] dark:bg-[#18181b] px-4 py-3">
					<div className="flex flex-col pr-4">
						<span className="text-sm font-semibold text-heading">
							<Tx text="Reset Semantic Layer" />
						</span>
						<span className="text-xs text-secondary">
							<Tx text="Deletes the semantic layer for every database, and rebuild it from scratch." />
						</span>
					</div>
					<Button
						theme={ButtonTheme.DangerOutline}
						onClick={() => setConfirmModalOpen(true)}
					>
						<Tx text="Reset" />
					</Button>
				</div>
			)}

			<ConfirmModal
				open={confirmModalOpen}
				title={t('ui.Reset Semantic Layer')}
				message={t('management.confirmResetMessage')}
				confirmLabel={t('ui.Reset')}
				onConfirm={handleReset}
				onCancel={() => setConfirmModalOpen(false)}
			/>
		</div>
	);
};
