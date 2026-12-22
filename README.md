# Cathode-grove

Cathode-grove is a dark Obsidian theme with pale green text on a near-black
background, green syntax highlighting and an orange text caret.

Install LiterationMono Nerd Font Mono for the intended spacing. If the font
is missing, Obsidian uses a system monospace font. In dark mode the theme
overrides the vault's font choices and base font size. Use Obsidian's zoom
to resize the interface and notes together.

## Installation

1. Note your current theme, base color scheme and accent color in Settings →
   Appearance so you can restore them later. If you're upgrading manually,
   save copies of `theme.css` and `manifest.json` outside the vault first.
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
To undo a manual upgrade, restore both saved files.

## Compatibility and development

The manifest specifies Obsidian 1.0.0 as the minimum version. Compatibility
with that version, macOS and mobile remains untested.

Run `make check` with Python 3 to validate the manifest, dark-only CSS scope,
colors, typography and text contrast. The checks require no Python packages.
Before releasing, inspect Source mode, Live Preview and Reading view, selections,
code blocks, links, navigation, dialogs and warning/error states in Obsidian.

## License

[MIT](LICENSE).
