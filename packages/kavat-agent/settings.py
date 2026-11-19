"""Kavat's settings as its brain reads them: settings.py <the system's> <yours> <written to>

The system's file has everything. Yours, ~/.config/kavat/agent.toml, has only what you
changed, and wins, setting by setting. OpenJarvis reads one file, so the two are written
as one each time it starts. A file of yours that cannot be read is left out, and said.
"""
import json
import sys
import tomllib


def merged(under, over):
    for name, value in over.items():
        if isinstance(value, dict) and isinstance(under.get(name), dict):
            merged(under[name], value)
        else:
            under[name] = value
    return under


def written(table, path=()):
    """A table as TOML: its own values first, then the tables inside it."""
    lines, inside = [], []
    for name, value in table.items():
        if isinstance(value, dict):
            inside.append((name, value))
        else:
            # a text is written as JSON writes it, which TOML reads the same
            shown = json.dumps(value, ensure_ascii=False) if isinstance(value, (str, list)) else str(value).lower() if isinstance(value, bool) else str(value)
            lines.append(f'{name} = {shown}')
    if path and (lines or not inside):
        lines.insert(0, f'[{".".join(path)}]')
    for name, value in inside:
        lines += [''] + written(value, path + (name,))
    return lines


def main():
    system, yours, out = sys.argv[1:]
    with open(system, 'rb') as file:
        settings = tomllib.load(file)
    try:
        with open(yours, 'rb') as file:
            merged(settings, tomllib.load(file))
    except FileNotFoundError:
        pass
    except (OSError, tomllib.TOMLDecodeError) as problem:
        print(f'kavat-agent: {yours} is left out: {problem}', file=sys.stderr)
    with open(out, 'w', encoding='utf-8') as file:
        file.write('# Written by kavat-agent each time it starts, from the system\'s settings and yours.\n')
        file.write('\n'.join(written(settings)).strip() + '\n')


if __name__ == '__main__':
    main()
