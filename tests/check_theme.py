import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PALETTE = {
    '#040805', '#b8ffca', '#1eff5a', '#0b140e', '#112319', '#173020',
    '#112f1c', '#285637', '#7fa88a', '#789e82', '#f07888', '#dfbd73',
    '#73cbbd', '#82aee8', '#b89bd8',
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
    variables = {}
    styles = {}
    for selectors, body in rule.findall(css):
        for selector in selectors.split(','):
            assert re.match(r'^\.theme-dark(?:\s|$)', selector.strip()), selector
        for declaration in body.split(';'):
            if not declaration.strip():
                continue
            name, value = map(str.strip, declaration.split(':', 1))
            for selector in selectors.split(','):
                styles.setdefault(selector.strip(), {})[name] = value
            assert name.startswith('--') or name in ('color', 'background-color'), name
            assert not re.search(r'font|size|spacing|width|height|opacity|animation|transition', name), name
            if name in ('--accent-h', '--accent-s', '--accent-l'):
                assert value == {'--accent-h': '136', '--accent-s': '100%',
                                 '--accent-l': '55.8823529412%'}[name]
            elif name.endswith('-rgb'):
                rgb = [int(part.strip()) for part in value.split(',')]
                assert len(rgb) == 3 and all(0 <= n <= 255 for n in rgb), value
                assert '#{:02x}{:02x}{:02x}'.format(*rgb) in PALETTE, value
            else:
                assert value in PALETTE, (name, value)
            if name.startswith('--'):
                assert selectors.strip() == '.theme-dark', selectors
                assert name not in variables, name
                variables[name] = value
    assert styles.get('.theme-dark .token.deleted', {}).get('color') == '#f07888', 'Reading view deletion color'
    expected = {
        '--background-primary': '#040805', '--text-normal': '#b8ffca',
        '--interactive-accent': '#1eff5a', '--text-on-accent': '#040805',
        '--text-selection': '#112f1c', '--text-faint': '#789e82',
        '--text-error': '#f07888', '--text-warning': '#dfbd73',
        '--color-cyan': '#73cbbd', '--code-comment': '#7fa88a',
        '--code-keyword': '#1eff5a', '--code-string': '#73cbbd',
        '--code-tag': '#b89bd8', '--code-value': '#b89bd8',
        '--nav-item-background-active': '#112f1c',
    }
    for name, value in expected.items():
        assert variables.get(name) == value, name
    for name, value in variables.items():
        if name.endswith('-rgb'):
            rgb = tuple(int(part.strip()) for part in value.split(','))
            assert variables[name[:-4]] == '#{:02x}{:02x}{:02x}'.format(*rgb), name
    text_colors = {variables[name] for name in variables
                   if name.startswith(('--text-', '--code-'))
                   and name not in ('--text-on-accent', '--text-on-accent-inverted',
                                    '--text-selection', '--text-highlight-bg', '--code-background')}
    text_colors.add('#82aee8')
    surfaces = {variables[name] for name in (
        '--background-primary', '--background-secondary', '--background-secondary-alt',
        '--background-modifier-hover', '--text-selection')}
    ratios = [contrast(text, background) for text in text_colors for background in surfaces]
    assert min(ratios) >= 4.5, min(ratios)
    assert contrast(variables['--text-on-accent'], variables['--interactive-accent']) >= 4.5
    return min(ratios)


manifest = json.loads((ROOT / 'manifest.json').read_text())
assert manifest['name'] == 'Cathode-grove'
assert manifest['author'].strip()
for field in ('version', 'minAppVersion'):
    assert re.fullmatch(r'\d+\.\d+\.\d+', manifest[field]), field
assert manifest['minAppVersion'] == '1.0.0'
css = (ROOT / 'theme.css').read_text()
minimum = check_css(css)
assert abs(contrast('#ffffff', '#000000') - 21) < 0.0001
for broken in (css.replace('.theme-dark', '.theme-light', 1),
               css.replace('--text-normal: #b8ffca', '--text-normal: #040805'),
               css.replace('--text-faint: #789e82', '--text-faint: #285637'),
               css.replace('--code-important: #dfbd73', '--code-important: #285637'),
               css.replace('.token.deleted', '.token.inserted'),
               css.replace('.token.deleted {\n  color: #f07888;', '.token.deleted {\n  color: #b89bd8;'),
               css + '\n.theme-dark { font-size: 20px; }'):
    try:
        check_css(broken)
    except AssertionError:
        pass
    else:
        raise AssertionError('Invalid theme passed validation')
print('Manifest, dark scope, palette, color-only CSS and mutation checks passed.')
print('Minimum tested text contrast: {:.2f}:1'.format(minimum))
