p = 'README.md'
s = open(p).read()
def rep(old, new, count=1):
    global s
    assert s.count(old) == count, (s.count(old), old[:60])
    s = s.replace(old, new)
rep('**[Design document](docs/DESIGN.md)** (in Spanish) · ', '**[Design document](docs/DESIGN.md)** · ')
rep('what is still to be verified (in Spanish) |', 'what is still to be verified |')
rep('what is still waiting for an answer (in Spanish) |', 'what is still waiting for an answer |')
rep('which ideas are worth taking (in Spanish) | [`reports/Ideas de otras distros Linux.md`](reports/Ideas%20de%20otras%20distros%20Linux.md) |',
    'which ideas are worth taking | [`reports/ideas-from-other-linux-distros.md`](reports/ideas-from-other-linux-distros.md) |')
rep('the test that confirms it (in Spanish) | [`reports/Modelo local para el agente Kavat.md`](reports/Modelo%20local%20para%20el%20agente%20Kavat.md) |',
    'the test that confirms it | [`reports/local-model-for-the-kavat-agent.md`](reports/local-model-for-the-kavat-agent.md) |')
rep('docs/DESIGN.md#decisiones', 'docs/DESIGN.md#decisions')
open(p, 'w').write(s)
