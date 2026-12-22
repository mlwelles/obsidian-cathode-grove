import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PALETTE = {
    '#040805', '#b8ffca', '#1eff5a', '#94cea3', '#5e8367', '#121b15',
    '#1a251d', '#1a291e', '#101812', '#ff9f0a', '#3f8f52', '#7dff95',
    '#55ff7d', '#3adf6a', '#9bffb8', '#6bd985', '#ff777b', '#ffd240',
    '#52e5d1', '#72afff', '#c092ff',
}
TYPOGRAPHY = {
    '--font-monospace': '"LiterationMono Nerd Font Mono", monospace',
    '--font-interface': 'var(--font-monospace)',
    '--font-text': 'var(--font-monospace)',
    '--font-preferred-size': '11.2px',
    '--font-ui-smaller': '11.2px',
    '--font-ui-small': '11.2px',
    '--font-ui-medium': '11.2px',
    '--line-height-normal': 'calc(18 / 11.2)',
    '--nav-item-size': '11.2px',
    '--nav-item-margin-bottom': '0',
    '--code-size': '9.6px',
}
CODE_BLOCK = {
    'font-family': 'var(--font-monospace)',
    'font-size': 'var(--code-size)',
    'line-height': '16px',
}


def luminance(color):
    channels = [int(color[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    linear = [v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4
              for v in channels]
    return sum(v * weight for v, weight in zip(linear, (0.2126, 0.7152, 0.0722)))


def contrast(first, second):
    lighter, darker = sorted((luminance(first), luminance(second)), reverse=True)
    return (lighter + 0.05) / (darker + 0.05)


def check_css(css):
    css = re.sub(r'/\*.*?\*/', '', css, flags=re.S)
    rule = re.compile(r'([^{}]+)\{([^{}]*)\}')
    assert not rule.sub('', css).strip(), 'Malformed or nested CSS'
    styles = {}
    for selectors, body in rule.findall(css):
        for selector in selectors.split(','):
            assert re.match(r'^\.theme-dark(?:\s|$)', selector.strip()), selector
        for declaration in body.split(';'):
            if not declaration.strip():
                continue
            name, value = map(str.strip, declaration.split(':', 1))
            for selector in selectors.split(','):
                declarations = styles.setdefault(selector.strip(), {})
                assert name not in declarations, name
                declarations[name] = value
    variables = styles.pop('.theme-dark')
    assert styles == {
        '.theme-dark .tree-item-self': {'line-height': '16.5px'},
        '.theme-dark .markdown-rendered pre': CODE_BLOCK,
        '.theme-dark .markdown-rendered pre code': CODE_BLOCK,
        '.theme-dark .cm-s-obsidian .HyperMD-codeblock': CODE_BLOCK,
        '.theme-dark ::selection': {'color': '#b8ffca', 'background-color': '#121b15'},
        '.theme-dark .cm-type': {'color': '#3adf6a'},
        '.theme-dark .cm-variable-3': {'color': '#3adf6a'},
        '.theme-dark .token.class-name': {'color': '#3adf6a'},
        '.theme-dark .cm-atom': {'color': '#55ff7d'},
        '.theme-dark .cm-def': {'color': '#9bffb8'},
        '.theme-dark .token.deleted': {'color': '#ff777b'},
    }, styles
    expected = {
        **TYPOGRAPHY,
        '--accent-h': '136', '--accent-s': '100%', '--accent-l': '55.8823529412%',
        '--background-primary': '#040805', '--background-secondary': '#040805',
        '--titlebar-background': '#040805', '--titlebar-background-focused': '#040805',
        '--ribbon-background': '#040805', '--status-bar-background': '#040805',
        '--background-secondary-alt': '#1a291e', '--background-modifier-hover': '#101812',
        '--menu-background': '#1a291e', '--modal-background': '#1a291e',
        '--background-modifier-border': '#1a251d', '--caret-color': '#ff9f0a',
        '--text-normal': '#b8ffca', '--text-muted': '#94cea3', '--text-faint': '#5e8367',
        '--interactive-accent': '#1eff5a', '--text-on-accent': '#040805',
        '--text-selection': '#121b15', '--nav-item-background-active': '#121b15',
        '--text-error': '#ff777b', '--text-warning': '#ffd240', '--color-cyan': '#52e5d1',
        '--code-background': '#121b15', '--code-normal': '#b8ffca',
        '--code-comment': '#3f8f52', '--code-function': '#9bffb8',
        '--code-keyword': '#1eff5a', '--code-string': '#7dff95',
        '--code-operator': '#6bd985', '--code-property': '#b8ffca',
        '--code-tag': '#55ff7d', '--code-value': '#55ff7d', '--code-important': '#55ff7d',
    }
    for name, value in expected.items():
        assert variables.get(name) == value, name
    for name, value in variables.items():
        assert name.startswith('--'), name
        if name in TYPOGRAPHY or name in ('--accent-h', '--accent-s', '--accent-l'):
            continue
        assert not re.search(r'font|size|spacing|width|height|opacity|animation|transition', name), name
        if name.endswith('-rgb'):
            rgb = tuple(int(part.strip()) for part in value.split(','))
            assert len(rgb) == 3 and all(0 <= n <= 255 for n in rgb), value
            assert variables[name[:-4]] == '#{:02x}{:02x}{:02x}'.format(*rgb), name
        else:
            assert value in PALETTE, (name, value)
    text_colors = {variables[name] for name in variables
                   if name.startswith(('--text-', '--code-'))
                   and name not in ('--text-on-accent', '--text-on-accent-inverted',
                                    '--code-size', '--code-comment', '--text-faint',
                                    '--text-selection', '--text-highlight-bg', '--code-background')}
    text_colors.add('#3adf6a')
    surfaces = {variables[name] for name in (
        '--background-primary', '--background-secondary', '--background-secondary-alt',
        '--background-modifier-hover', '--text-selection')}
    ratios = [contrast(text, background) for text in text_colors for background in surfaces]
    assert min(ratios) >= 4.5, min(ratios)
    assert contrast(variables['--text-on-accent'], variables['--interactive-accent']) >= 4.5
    dim = min(contrast(variables['--text-faint'], bg) for bg in surfaces)
    comments = contrast(variables['--code-comment'], variables['--code-background'])
    assert round(dim, 2) == 3.56 and round(comments, 2) == 4.41
    return min(ratios), dim, comments


manifest = json.loads((ROOT / 'manifest.json').read_text())
assert manifest['name'] == 'Cathode-grove'
assert manifest['author'].strip()
for field in ('version', 'minAppVersion'):
    assert re.fullmatch(r'\d+\.\d+\.\d+', manifest[field]), field
assert manifest['minAppVersion'] == '1.0.0'
css = (ROOT / 'theme.css').read_text()
minimum, dim, comments = check_css(css)
assert abs(contrast('#ffffff', '#000000') - 21) < 0.0001
for broken in (css.replace('.theme-dark', '.theme-light', 1),
               css.replace('--text-normal: #b8ffca', '--text-normal: #040805'),
               css.replace('--text-faint: #5e8367', '--text-faint: #94cea3'),
               css.replace('--code-important: #55ff7d', '--code-important: #1a251d'),
               css.replace('--code-comment: #3f8f52', '--code-comment: #94cea3'),
               css.replace('--caret-color: #ff9f0a', '--caret-color: #1eff5a'),
               css.replace('LiterationMono Nerd Font Mono', 'Hack'),
               css.replace('--font-preferred-size', '--font-text-size'),
               css.replace('calc(18 / 11.2)', '1.5'),
               css.replace('16.5px', '18px'),
               css.replace('9.6px', '11.2px'),
               css.replace('16px', '18px'),
               css.replace('.token.deleted', '.token.inserted'),
               css.replace('.token.deleted {\n  color: #ff777b;', '.token.deleted {\n  color: #c092ff;'),
               css + '\n.theme-dark { font-size: 20px; }'):
    assert broken != css
    try:
        check_css(broken)
    except AssertionError:
        pass
    else:
        raise AssertionError('Invalid theme passed validation')
print('Manifest, dark scope, palette, typography and mutation checks passed.')
print(f'Minimum contrast for ordinary text is {minimum:.2f}:1.')
print(f'Matrix dim text on raised surfaces is {dim:.2f}:1 and code comments are {comments:.2f}:1.')
