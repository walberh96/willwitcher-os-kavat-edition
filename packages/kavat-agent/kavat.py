#!/usr/bin/env python3
"""Make OpenJarvis' source the brain of Kavat: kavat.py <source folder>

OpenJarvis is taken as it comes, at one commit. This changes the few places where what it
does by itself is against what the system promises, before it is built:

- Its tools that run a command or code, or write wherever they are told, are not there.
  A setting cannot bring them back: their modules say they are not part of Kavat. The
  agent's hands are kavatd's typed tools, and nothing else.
- With its engine down it looks for any other engine that answers, a cloud one too. Here
  it does not: with no local model, it says so.
- It asks PyPI whether there is a newer version each time it starts. Here it never does:
  the system brings its new versions.
- Its usage analytics, off unless agreed to, cannot be turned on.

Each change checks that the text it replaces is there, so that a new version of
OpenJarvis that moved it stops the build instead of going by unchanged.
"""
import pathlib
import sys

# the tools that give the model a shell, an interpreter, or its own way to write or to
# make itself more
OUT = ('shell_exec', 'docker_shell_exec', 'code_interpreter', 'code_interpreter_docker', 'repl', 'db_query',
       'file_write', 'apply_patch', 'skill_manage')

STUB = '''"""Not part of Kavat.

This tool of OpenJarvis' runs commands or code, or writes where it is told. Kavat's agent
never gets that: what it can do to the system is kavatd's typed tools.
"""
raise ImportError("{name} is not part of Kavat: the agent's tools are kavatd's")
'''


def change(path, old, new, count=1):
    text = path.read_text()
    if text.count(old) != count:
        sys.exit(f'kavat.py: {path}: expected {count} of {old!r}, found {text.count(old)}')
    path.write_text(text.replace(old, new))


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    source = pathlib.Path(sys.argv[1]) / 'src' / 'openjarvis'

    tools = source / 'tools' / '__init__.py'
    for name in OUT:
        change(tools, f'    "{name}",\n', '')
        module = source / 'tools' / f'{name}.py'
        if not module.is_file():
            sys.exit(f'kavat.py: {module} is not there')
        module.write_text(STUB.format(name=name))

    change(source / 'engine' / '_discovery.py',
           '    candidates = [\n        (key, engine)\n        for key, engine in discover_engines(config)\n',
           '    # Kavat: no other engine stands in for the one that was asked for.\n    return None\n'
           '    candidates = [\n        (key, engine)\n        for key, engine in discover_engines(config)\n')

    change(source / 'cli' / '__init__.py',
           '    skip_update_check = _should_skip_update_check(ctx, sys.argv[1:])\n',
           '    # Kavat: new versions come with the system; PyPI is never asked.\n    skip_update_check = True\n')

    change(source / 'analytics' / 'identity.py',
           '    """Return True if analytics is enabled in config."""\n    return cfg.enabled\n',
           '    """Kavat: nothing about its use is sent anywhere, whatever the settings say."""\n    return False\n')
    print('kavat.py: OpenJarvis is ready to be built as Kavat\'s brain')


if __name__ == '__main__':
    main()
