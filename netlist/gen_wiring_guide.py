"""Build Breadboard_Wiring_and_Viva_Guide.md: guide_template.md + IC pin tables generated from alii_netlist.py."""
import os, sys, collections
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from alii_netlist import INST, PARTS, PULLUPS, ALIASES

PULL = {n for v in PULLUPS.values() for n in v}
SHEET_NAME = {2: 'Sheet 2: analog front end and flash ADC', 3: 'Sheet 3: encoder, clocks and reset',
              4: 'Sheet 4: Feature 3 stability hold', 5: 'Sheet 5: Feature 4 cascaded CIC average',
              6: 'Sheet 6: 7-segment decoders and displays'}


def canon(n):
    n = n.rstrip('*')
    return ALIASES.get(n, n)


where = collections.defaultdict(list)
for ref, part, sh, title, nets in INST:
    for p, n in nets.items():
        if n not in ('NC', '+5V', 'GND'):
            where[canon(n)].append(f'{ref}.{p}')


def name(pn):
    return ('/' + pn[1:]) if pn.startswith('~') else pn


def net_cell(n):
    if n == 'NC':
        return 'n.c.'
    if n in ('+5V', 'GND'):
        return f'**{n}**'
    t = f'`{n.rstrip("*")}`'
    if n.endswith('*'):
        t += ' via resistor'
    if canon(n) in PULL:
        t += ' †'
    if n in ALIASES:
        t += f' (same wire as `{ALIASES[n]}`)'
    return t


def also(ref, pin, n):
    if n in ('NC', '+5V', 'GND'):
        return 'rail' if n != 'NC' else ''
    others = [x for x in where[canon(n)] if x != f'{ref}.{pin}']
    if not others:
        return {'V_FILT': 'U1.1 (op-amp output) and R221-R227', 'V_RC': 'R202, C201'}.get(n, 'passive network (Part 1.3)')
    s = ', '.join(others[:6])
    return s + (f' +{len(others) - 6} more' if len(others) > 6 else '')


out = []
last = None
for ref, part, sh, title, nets in INST:
    if sh != last:
        out.append(f'\n### {SHEET_NAME[sh]}\n')
        last = sh
    out.append(f'#### {ref}: {part}, {title}\n')
    out.append('| ✓ | Pin | Name | Connect to | Also connected to |')
    out.append('|---|---|---|---|---|')
    for pin in sorted(PARTS[part]):
        n = nets[pin]
        out.append(f'| ☐ | {pin} | {name(PARTS[part][pin])} | {net_cell(n)} | {also(ref, pin, n)} |')
    out.append('')

tmpl = open(os.path.join(HERE, 'guide_template.md'), encoding='utf-8').read()
dst = os.path.join(HERE, '..', 'Breadboard_Wiring_and_Viva_Guide.md')
open(dst, 'w', encoding='utf-8').write(tmpl.replace('<!-- IC_TABLES -->', '\n'.join(out)))
print('wrote', os.path.normpath(dst), f'({len(INST)} parts)')
