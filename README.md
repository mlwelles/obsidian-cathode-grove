# Cathode-grove

A dark Obsidian theme with pale green text on a near-black background and bright
green accents. It changes colors in Source mode, Live Preview, Reading view and
app chrome while preserving Obsidian's typography, spacing and layout.

Errors are red, warnings amber and information cyan. Code uses green keywords,
cyan strings, blue types, violet constants and muted green comments. Syntax
colors can differ between Source mode, Live Preview and Reading view.

## Installation

1. Note your current theme, base color scheme and accent color in Settings →
   Appearance so you can restore them later.
2. Download [manifest.json](https://raw.githubusercontent.com/mlwelles/obsidian-cathode-grove/main/manifest.json)
   and [theme.css](https://raw.githubusercontent.com/mlwelles/obsidian-cathode-grove/main/theme.css) into
   `<vault>/.obsidian/themes/Cathode-grove/`. If your vault uses a custom
   configuration folder, replace `.obsidian` with that folder's name.
3. Reopen Settings → Appearance to refresh the installed theme list, then choose
   Cathode-grove and set the base color scheme to Dark. If the theme is still
   absent from the list, restart Obsidian.

The theme uses background `#040805`, text `#b8ffca` and accent `#1eff5a`.
It provides no light variant. CSS snippets and plugins can override its colors.

## Rollback

Select your previous theme and restore your base color scheme and accent color
in Settings → Appearance. You can then remove the `Cathode-grove` theme folder.
When upgrading manually, keep the previous two theme files outside the vault
until you have checked the new version; restore both files to undo the upgrade.

## Compatibility and development

The declared minimum is Obsidian 1.0.0, following its
[theme migration guide](https://obsidian.md/blog/1-0-theme-migration-guide/);
compatibility with that version has not been tested. Colors were verified in
Source mode, Live Preview and Reading view on Linux with Obsidian 1.15.1.
macOS and mobile have not been tested.

Run `make check` with Python 3 to validate the manifest, dark-only CSS scope,
color-only declarations and text contrast. The checks require no Python packages.
Before releasing, inspect Source mode, Live Preview and Reading view, selections,
code blocks, links, navigation, dialogs and warning/error states in Obsidian.

## License

[MIT](LICENSE).
