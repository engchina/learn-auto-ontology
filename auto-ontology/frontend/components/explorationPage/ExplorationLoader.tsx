// SPDX-FileCopyrightText: Copyright (c) 2026, NVIDIA CORPORATION & AFFILIATES.
// All rights reserved.
// SPDX-License-Identifier: Apache-2.0

'use client';

import Image from 'next/image';
import { Tx } from '@/common/i18n';

type ExplorationLoaderProps = {
	overlay?: boolean;
};

export const ExplorationLoader = ({ overlay = false }: ExplorationLoaderProps) => (
	<div
		className={`flex h-full w-full flex-col items-center justify-center bg-zinc-50 dark:bg-[#0b0b0d]${
			overlay ? ' absolute inset-0 z-10' : ''
		}`}
		role="status"
		aria-label="Loading exploration"
	>
		<Image
			src="/exploration-loader.svg"
			alt=""
			width={720}
			height={430}
			unoptimized
			loading="eager"
			className="h-auto w-full max-w-[720px] dark:hidden"
		/>
		<Image
			src="/exploration-loader-dark.svg"
			alt=""
			width={720}
			height={430}
			unoptimized
			loading="eager"
			className="hidden h-auto w-full max-w-[720px] dark:block"
		/>
		{/* Kept out of the SVG so the catalog can translate it. */}
		<p className="-mt-6 animate-pulse text-sm text-[#787878]">
			<Tx text="Finding nodes. Stretching relationships. Will be ready in a snap…" />
		</p>
	</div>
);
