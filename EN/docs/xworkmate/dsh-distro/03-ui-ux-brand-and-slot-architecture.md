---
title: "XWorkmate DSH Distribution: Brand Visuals, Slot System, and UI/Interaction Design Guidelines"
description: Summarizes XWorkmate v1.2.9 brand replacement, dual-theme palette, Cloud-Web-only mobile UX (html[data-xw-surface="cloud-web"]), marketplace consolidation, account settings scoping, and dsh-better-sidebar rules on DeepSeek Harness 0.4.0-rc.1.
entity: xworkmate
doc_type: architecture
lang: en
slug: xworkmate-dsh-distro-03-ui-ux-brand-and-slot-architecture
status: published
updated: 2026-12-30
tags:
- xworkmate
- ui-ux
- branding
- deepseek-harness
- slots
---

# 03. Brand Visuals, Slot System, and UI/Interaction Design Guidelines

## 1. Visual and Brand Baseline

- **Official brand icon**: Uses `assets/branding/xmate_desktop_logo.svg` (the warm-orange rounded Worky-Bot robot icon) and its PNG variants as the single visual source of truth across the top-left brand slot, empty-state hero icon, app icon, and page identities — completely removing the upstream whale logo, the local-build DSH label, and the dark commit-hash badge.
- **Dual-theme design tokens**:

| Semantic Role | Light Mode | Dark Mode (`body[data-ds-dark-theme]`) |
| :--- | :--- | :--- |
| Sidebar background `--xw-sidebar-bg` | `#F4F6FA` | `#171C28` |
| Main canvas background `--xw-canvas-bg` | `#FFFFFF` | `#141422` |
| Primary accent `--xw-accent-primary` | `#0B57D0` | `#4B8FE8` |
| Subtle divider border `--xw-border-subtle` | `#E4E8F0` | `#2B3245` |
| Card border radius | `12px–14px` | `12px–14px` |

- **Navigation icon consistency**: All primary left-sidebar icons uniformly use `16×16` monochrome linear SVGs (`stroke="currentColor"`, `strokeWidth="1.5–1.75"`). Mixing colored emojis or Unicode symbols is strictly prohibited.

---

## 2. DSH `0.4.0-rc.1` Core UI Slot Mapping & Cloud-Web Mobile Adaptation

| Target Region | Upstream DSH Slot / Service | XWorkmate Takeover Plugin and Strategy |
| :--- | :--- | :--- |
| Top-left brand icon & wordmark | `sidebar.brand.mark`, `sidebar.brand.name` | `xworkmate-ui-brand` (disables `ui-brand-official` via `cordis.patch.yml`) |
| Empty-home brand icon & copy | `conversation.hero.brand.mark`, `conversation.hero.frame`, `@deepseek-ai/dsh-client-locale` (`conversation` namespace) | `xworkmate-ui-brand` replaces the whale icon and overrides `hero.headline` / `hero.preview` / `placeholder.hero`, replacing the upstream Chinese preview headline |
| Home quick-launch cards | `conversation.input.dock` | `xworkmate-ui-home` renders a 2×2 card grid in empty state (`dsh-chat-import`, `/deja`, `AgentTeams`, `ai-desktop.svc.plus`) |
| Primary left navigation | `sidebar.panellist` + `main` | Keeps core entries lean; does **not** bundle a workbench analytics placeholder page (registered on demand by optional plugin `dsh-workbench-analytics`) |
| Plugin marketplace consolidation | `plugins.tab` (`dsh-client-ui-plugin-manager`) vs `sidebar.panellist` | `dshmarket` already registers `plugins.tab` inside the Plugins page (displaying `Installed \| Marketplace` tabs at the top); the redundant standalone Marketplace entry in the left sidebar is collapsed/unpinned by default |
| Right and bottom workbench | `sidebarRight` / `dsh-better-sidebar` | `dsh-better-sidebar` is the sole preferred workbench (files/editor/changes/terminal/subagents); `ui-sidebar-files` is disabled in `profile/cordis.patch.yml`, while underlying dependencies `ui-sidebar-right`, `ui-sidebar-documentpreview`, and `ui-sidebar-terminal` are retained |
| Account and remote connectivity settings | `settings.section` (`xworkmate-account`, `xconnect-one`) | `dsh-xworkmate-account` and `dsh-xconnect-one` render structured card forms in the Settings page |
| LiteLLM Resource Center | `sidebar.panellist` (`dsh-litellm-panel`) | Unified Gateway / Models / MCP / Skills / Spend; normal tenants automatically receive a 5-tab read-only view |
| Cloud-Web mobile responsive UI | `html[data-xw-surface="cloud-web"]` | Mobile drawer, touch spacing, and single-column adaptations activate **exclusively on the Cloud-Web surface**, leaving desktop layouts untouched |

---

## 3. Five UI/Slot Pitfalls Exposed on First Live Launch and Design Rules

All issues below were discovered during live first-launch screenshot reviews of `XWorkmate.app` and line-by-line inspection of upstream source (`@deepseek-ai/dsh-client-ui-*` types and runtime artifacts):

### 1. `ctx.theme.overrideTokens()` Allowlist Check Blocking Brand Registration
- **Symptom**: Top-left still showed the whale logo plus the upstream local build version label, and the home center still showed the whale.
- **Root cause**: `ThemeRuntime.overrideTokens(source, tokens)` calls `validateOverrides()` internally to strictly validate token names. Passing custom `--xw-*` keys threw an exception, aborting `xworkmate-ui-brand`'s `apply()` before registering `sidebar.brand.*` and `conversation.hero.brand.mark`.
- **Rule**: Inject custom `--xw-*` variables only via `ctx.effect` `<style>` tags; objects passed to `ctx.theme.overrideTokens()` must contain only valid `--dsw-*` keys with exception isolation, and brand slots must register first.

### 2. Duplicate Home Hero / Workspace Buttons and Orphaned CSS
- **Symptom**: Upstream preview headline + default workspace stacked vertically above `xworkmate-ui-home`'s second title + gray unstyled workspace picker button, and uninjected `src/styles.css` caused card titles and badges to collide.
- **Rule**:
  - Reuse DSH's native hero container and native default workspace / standard mode toolbar, replacing the branding and copy via `conversation.hero.brand.mark` + `dsh-client-locale`.
  - `conversation.input.dock` renders only the polished 2×2 launch cards — no duplicate headline or unstyled workspace button.
  - All runtime CSS for browser plugins must be injected inline with `src/client.tsx` and removed in the `ctx.effect` cleanup callback, leaving no unloaded orphaned `.css` files.

### 3. `settings.models.sign-in` Leaking the Full Login Form Into the Narrow Left Sidebar
- **Symptom**: When no model was configured on first launch, the full unstyled `XWorkmate Account` login form expanded directly at the bottom of the 240px left sidebar, clipping the `Sign In` button.
- **Root cause**: `dsh-client-ui-settings-general` owns `sidebar.settings` and hosts `settings.onboarding`, which in turn renders `settings.models.sign-in`.
- **Rule**: Place the full form only inside `settings.section` (`id: 'svcplus-account'`); `settings.models.sign-in` may render only a compact CTA card/button that never breaks the narrow sidebar layout.

### 4. Full-Width Text Button Overflowing `sidebar.footer.action`
- **Symptom**: The `accounts.svc.plus` operator text label was squeezed between `ds-harness-remote` and `dsh-chat-import` icons and wrapped onto two lines.
- **Rule**: `sidebar.footer.action` is a compact horizontal icon bar. Place an equal-height monochrome icon button (with status dot and tooltip) that opens the `svcplus-account` Settings page when clicked.

### 5. Reflecting Built-In Plugin Disable/Uninstall Policy in the UI
- For `XConnect-One` and all other 16 built-in curated extensions:
  - Allow users to **independently disable/re-enable** them on the config page or plugin list (`userToggleable: true`).
  - Do not render destructive Uninstall / Delete action buttons in the UI (`data-removable="false"`), preventing accidental removal of the distribution's out-of-the-box baseline.
- For standalone optional plugins (such as `dsh-workbench-analytics`):
  - Retain standard third-party plugin behavior; disabling or uninstalling removes their sidebar entry, main panel, HTTP routes, and `<style>` tags cleanly via `ctx.effect` with zero residue.
