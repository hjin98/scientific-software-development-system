"""Bounded exact-text comparisons; semantic review remains separate."""
from pathlib import Path
import re
import subprocess

root = Path('/tmp/codex-review-220')
def norm(text):
    return ' '.join(text.split())
def show(ref, path):
    return subprocess.check_output(['git', '-C', str(root), 'show', f'{ref}:{path}'], text=True)
manual = 'orchestrator/docs/ssds-8.0-architecture.md'
cat = 'orchestrator/docs/ssds-8.0-mechanism-catalogue.md'
draft = (root / 'qualification/ssds80/PROPOSED-MANUAL-BATCH-2026-11-28-DRAFT.md').read_text()
block = draft.split('## 1. Texts', 1)[1].split('## 2.', 1)[0]
quotes = [norm(re.sub(r'^> ?', '', q, flags=re.M)) for q in re.findall(r'(?:^>.*\n?)+', block, re.M)]
assert len(quotes) == 12, len(quotes)
for index, path in [(1, manual), (5, cat), (7, cat), (9, cat)]:
    count = norm(show('c7df9502', path)).count(quotes[index])
    print(f'A15 old anchor {index}: {count} occurrence(s) at c7df9502')
    assert count == 1
batch = (root / 'qualification/ssds80/GATE-LIFT-STAGE-S-ROUND-SSDS-8.0.md').read_text()
batch = batch.split('### Proposed Manual and catalogue text (PROPOSED;', 1)[1]
batch = batch.split('### Proposed 7b-i repair', 1)[0]
batch = re.sub(r'^\s*> ?', '', batch, flags=re.M)
batch = norm(batch).replace('[proposed; SD-260]', '[SD-260, SD-273]').replace('**', '')
for index in (0, 2, 3, 4, 6, 8, 10, 11):
    text = quotes[index].replace('**', '')
    if index == 8:
        # Batch14 elides this retained base context as "the write scope ...".
        text = text.removeprefix('`affected` units and ')
    if index == 10:
        # Batch14 gives only the option-B addition, not the unchanged condition prefix.
        assert text.startswith(quotes[9] + ' ')
        text = text[len(quotes[9]) + 1:].removesuffix(';')
    print(f'A15 new clause {index}: exact normalized batch14 substring = {text in batch}')
    assert text in batch
assert show('c7df9502', manual) == (root / manual).read_text()
delta = subprocess.check_output(['git', '-C', str(root), 'diff', 'c7df9502', 'HEAD', '--', cat], text=True)
assert delta.count('\n-Each Resolution') == delta.count('\n+Each Resolution') == 1
minus = next(line[1:] for line in delta.splitlines() if line.startswith('-Each Resolution'))
plus = next(line[1:] for line in delta.splitlines() if line.startswith('+Each Resolution'))
assert minus.replace('(`ResolutionRef` below)', '(`ResolutionRef` above)') == plus
print('Manual unchanged from c7df9502; catalogue only ResolutionRef below->above correction.')
for path in (manual, cat):
    text = (root / path).read_text()
    assert 'QUALIFIED ACCEPT remains capped at `P`, and GATE never discharges provisionally' in text
    print(f'A14 sample in {path}: QUALIFIED cap and no provisional GATE preserved.')
assert 'for one admitted while `s` was `UNGOVERNED` the sentence stands as written' in (root / cat).read_text()
print('A13 sample: erratum preserves UNGOVERNED unresolved case.')
