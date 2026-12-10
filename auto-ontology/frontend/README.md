<!--
SPDX-FileCopyrightText: Copyright (c) 2026, NVIDIA CORPORATION & AFFILIATES.
All rights reserved.
SPDX-License-Identifier: Apache-2.0
-->

This is a [Next.js](https://nextjs.org) app. **The Python API in `python/` must be running** for `/data` and other API-backed routes. See the **[root README](../../README.md)** for full setup.

## Getting Started

From the repo root:

```bash
pnpm dev
```

This starts both the Next.js dev server (port **3001**) and the FastAPI backend (port **8000**) via Turborepo.

Open **http://localhost:3001**.

You can start editing the page by modifying `app/page.tsx`. The page auto-updates as you edit the file.

This project uses [`next/font`](https://nextjs.org/docs/app/building-your-application/optimizing/fonts) to automatically optimize and load [Geist](https://vercel.com/font), a new font family for Vercel.

## Internationalization (i18n)

The UI ships in three languages: **English (default), Japanese, and Simplified Chinese**.
Users switch at any time under **Settings → Language**; the choice is persisted per browser in
`localStorage` (`ao-locale`) and, when unset, is auto-detected from the browser language
(`ja*` → 日本語, `zh*` → 简体中文, otherwise English).

How it is built (see `common/i18n/`):

- `messages/en.ts` is the canonical catalog and defines the `Messages` type.
  `messages/ja.ts` and `messages/zh.ts` are typed against it, so a missing or
  extra key fails the TypeScript build — catalogs cannot drift apart.
- `locale.ts` owns the store (storage key, browser detection, pub/sub),
  mirroring the pattern in `lib/theme.ts`.
- `index.tsx` exposes `useT()` (typed dot-path `t('nav.chat')` with `{param}`
  interpolation) and `useLocale()`; `I18nProvider` in the root layout keeps
  `document.documentElement.lang` in sync.

Three translation layers, most automated first:

1. **Phrase pass-through** (`phrase.ts`): shared primitives translate plain
   strings through a flat English→localized phrase map derived from the
   catalogs. Wired into `Text`, `Button`, `SelectButton`, `EmptyState`,
   `SettingsSection`, `SettingsRow`, `TextInput` (incl. `placeholder`),
   `GlobalSearch`, and `translateNode()` for string leaves inside ReactNode
   trees (button labels next to icons, etc.). Unknown strings pass through,
   so data values never get touched.
2. **Catalog phrases** (`messages/ui.{en,ja,zh}.ts`): the bulk dictionary
   (~420 phrases) extracted from the codebase. `ui.en.ts` defines `UiEn`;
   `ui.ja.ts` / `ui.zh.ts` are typed against it so they cannot drift.
3. **Explicit `t()`** (`useT()`): typed dot-path keys with `{param}`
   interpolation for structured UI (nav, settings nav, feature-flag registry,
   toasts). Phrase-catalog keys are addressed as `ui.<English phrase>`, e.g.
   `t('ui.Reset Semantic Layer')`. Add handwritten keys to `en.ts` and fill in
   `ja.ts` / `zh.ts`; TS points at every gap. Unknown keys fall back to
   English, then to the key itself.

Regenerating coverage (scripts in `tools/`, run from the repo root):

```bash
python3 tools/extract-phrases.py > /tmp/phrases.txt   # scan tsx for UI strings
python3 tools/translate-phrases.py /tmp/phrases.txt   # local LLM → ja/zh, merges
python3 tools/gen-ui-catalog.py                       # writes ui.*.ts
python3 tools/sweep-raw.py                            # wraps raw JSX text in <Tx>
```

`extract-phrases.py` collects JSX text nodes and `placeholder`/`aria-label`/
`title`/`label` attributes; `sweep-raw.py` rewrites `>phrase<` text nodes into
`<Tx text="…"/>` (adding the import) so pass-through reaches them.

Known untranslated categories (by design or pending):

- Strings rendered from data arrays (e.g. filter option labels built in
  module-level constants) and raw `<input placeholder>` outside `TextInput`.
- Business content from the database (table/column descriptions, zone names,
  role names) — that is data, not UI chrome, and stays in its stored language.
- The Language nav item reuses the `Description` icon glyph; swap it for a
  globe glyph if the design set ever ships one.

Feature-flag names/descriptions on Settings → Configuration are translated
from the catalog keyed by flag key (`management.flags.*`); the generated
registry (`lib/featureFlags.generated.ts`) stays the source of truth for
grouping/defaults.

## Learn More

To learn more about Next.js, take a look at the following resources:

- [Next.js Documentation](https://nextjs.org/docs) - learn about Next.js features and API.
- [Learn Next.js](https://nextjs.org/learn) - an interactive Next.js tutorial.

You can check out [the Next.js GitHub repository](https://github.com/vercel/next.js) - your feedback and contributions are welcome!

run auto_ontology from root - cd auto_ontology && uv run --project .. uvicorn server.main:app --reload --host 127.0.0.1 --port 3001
