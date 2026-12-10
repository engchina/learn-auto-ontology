// SPDX-FileCopyrightText: Copyright (c) 2024-2026, NVIDIA CORPORATION & AFFILIATES.
// All rights reserved.
// SPDX-License-Identifier: Apache-2.0

'use client';

import Link from 'next/link';
import { usePathname } from 'next/navigation';
import { Icon, IconName } from '@/common/icons';
import { type MessageKey, useT } from '@/common/i18n';
type NavItem = { labelKey: MessageKey; href: string; icon: IconName };
type NavSection = { titleKey: MessageKey; items: NavItem[] };

const CONNECTIONS_NAV_ITEM: NavItem = {
	labelKey: 'settingsNav.connections',
	href: '/settings/connections',
	icon: IconName.Connection,
};
const TAGS_NAV_ITEM: NavItem = {
	labelKey: 'settingsNav.tags',
	href: '/settings/tags',
	icon: IconName.Tag,
};
const RULES_NAV_ITEM: NavItem = {
	labelKey: 'settingsNav.rules',
	href: '/settings/rules',
	icon: IconName.Lightning,
};
const SEMANTIC_INPUT_NAV_ITEM: NavItem = {
	labelKey: 'settingsNav.semanticInput',
	href: '/settings/semantic-input',
	icon: IconName.SemanticFabric,
};
// The route keeps its original `/settings/management` path; only the label changed.
const CONFIGURATION_NAV_ITEM: NavItem = {
	labelKey: 'settingsNav.configuration',
	href: '/settings/management',
	icon: IconName.Settings,
};
const THEMES_NAV_ITEM: NavItem = {
	labelKey: 'settingsNav.themes',
	href: '/settings/themes',
	icon: IconName.Theme,
};
const LANGUAGE_NAV_ITEM: NavItem = {
	labelKey: 'settingsNav.language',
	href: '/settings/language',
	icon: IconName.Description,
};
const PROFILE_NAV_ITEM: NavItem = {
	labelKey: 'settingsNav.profile',
	href: '/settings/profile',
	icon: IconName.UserRole,
};
const USERS_NAV_ITEM: NavItem = {
	labelKey: 'settingsNav.users',
	href: '/settings/users',
	icon: IconName.UserManagement,
};
const GROUPS_NAV_ITEM: NavItem = {
	labelKey: 'settingsNav.groups',
	href: '/settings/groups',
	icon: IconName.Users,
};
const SSO_NAV_ITEM: NavItem = {
	labelKey: 'settingsNav.sso',
	href: '/settings/sso',
	icon: IconName.Access,
};
const IMPORT_EXPORT_NAV_ITEM: NavItem = {
	labelKey: 'settingsNav.importExport',
	href: '/settings/import-export',
	icon: IconName.Upload,
};

const rowClassName = (selected: boolean) =>
	`flex items-center gap-1 rounded-lg py-1.5 pl-1 pr-2 text-sm no-underline transition-colors ${
		selected
			? 'bg-action-selected text-action-text'
			: 'text-body hover:bg-action-light-hover hover:text-action-text'
	}`;

export type SettingsNavProps = {
	/** Icon-only rail with a divider between sections, for the collapsed panel. */
	collapsed?: boolean;
};

// The whole Settings section is admin-only (gated in app/settings/layout.tsx),
// so no per-item role checks are needed here.
export const SettingsNav = ({ collapsed = false }: SettingsNavProps) => {
	const pathname = usePathname();
	const t = useT();

	const sections: NavSection[] = [
		{
			titleKey: 'settingsNav.sectionSystem',
			items: [
				CONNECTIONS_NAV_ITEM,
				SEMANTIC_INPUT_NAV_ITEM,
				CONFIGURATION_NAV_ITEM,
				THEMES_NAV_ITEM,
				LANGUAGE_NAV_ITEM,
			],
		},
		{ titleKey: 'settingsNav.sectionSettings', items: [TAGS_NAV_ITEM, RULES_NAV_ITEM] },
		{
			titleKey: 'settingsNav.sectionManagement',
			items: [
				PROFILE_NAV_ITEM,
				USERS_NAV_ITEM,
				GROUPS_NAV_ITEM,
				SSO_NAV_ITEM,
				IMPORT_EXPORT_NAV_ITEM,
			],
		},
	];

	const isSelected = (item: NavItem) =>
		pathname === item.href || pathname.startsWith(`${item.href}/`);

	if (collapsed) {
		return (
			<nav
				className="flex flex-col items-center gap-3 px-1 pt-4"
				aria-label="Settings sections"
			>
				{sections.map((section, index) => (
					<div key={section.titleKey} className="flex w-full flex-col items-center gap-3">
						{index > 0 && (
							<div className="h-px w-full bg-[var(--color-menu-divider)]" />
						)}
						{section.items.map((item) => (
							<Link
								key={item.href}
								href={item.href}
								aria-label={t(item.labelKey)}
								title={t(item.labelKey)}
								aria-current={isSelected(item) ? 'page' : undefined}
								className={`flex h-6 w-6 items-center justify-center rounded ${
									isSelected(item)
										? 'bg-action-selected text-action-text'
										: 'text-body hover:bg-action-light-hover hover:text-action-text'
								}`}
							>
								<Icon name={item.icon} className="h-6 w-6" aria-hidden />
							</Link>
						))}
					</div>
				))}
			</nav>
		);
	}

	return (
		<nav
			className="flex min-h-0 flex-1 flex-col gap-y-1 overflow-y-auto p-4"
			aria-label="Settings sections"
		>
			{sections.map((section) => (
				<div key={section.titleKey} className="flex flex-col gap-y-1">
					<p className="py-1.5 text-xs text-secondary">{t(section.titleKey)}</p>
					{section.items.map((item) => (
						<Link
							key={item.href}
							href={item.href}
							aria-current={isSelected(item) ? 'page' : undefined}
							className={rowClassName(isSelected(item))}
						>
							<Icon name={item.icon} className="h-6 w-6 shrink-0" aria-hidden />
							<span className="whitespace-nowrap">{t(item.labelKey)}</span>
						</Link>
					))}
				</div>
			))}
		</nav>
	);
};
