"""Structurally compare a Proteus netlist export against alii_netlist.py (the single source of truth).

Net NAMES are ignored: only connectivity counts (which pins share a wire), so Proteus auto-names like #00012 are fine.
Parts must use the same reference designators as alii_netlist.py (U16, U27, ...).

Checks, for every part in the chosen scope:
  MISSING PART   a netlist part is not in the export
  PART TYPE      export value differs from the netlist part (e.g. 74LS161 vs 74HC161)  [warning]
  OPEN           pins that must share a net are not all connected (pin absent, or split over several nets)
  SHORT          pins of two different netlist nets are on one Proteus net
  RAIL           a pin tied to +5V/GND in the netlist is on the wrong rail or a signal net
  NC             a pin that must be unconnected is wired to another in-scope pin
  EXTRA PART     an IC-type part (74xx, 4xxx, 555, 7448, 7SEG-...) that is not in this scope: leftovers from Rev A
                 (e.g. 4082, 7448, 7SEG-BCD) or parts of another sub-circuit. Passives and stimulus are ignored.
Pins whose net has no other in-scope pin (boundary nets, e.g. inputs driven by a LOGICSTATE) are only checked
for SHORT. IC power pins may be hidden in Proteus, so a missing VCC/GND pin is not an error.

Input formats (auto-detected):
  Tango   [ REF / footprint / value ]  ( NETNAME / REF-PIN ... )      <- Proteus: Tools > Netlist Compiler > TANGO
  CSV     ref,pin,net  (one connection per line, header optional)

Usage:
  python netlist/compare_proteus.py EXPORT.net --scope f3|f4|all
  python netlist/compare_proteus.py --selftest
"""
import argparse, collections, os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from alii_netlist import INST, POWER, ALIASES  # noqa: E402

RAIL = {'+5V': '+5V', 'VCC': '+5V', 'VDD': '+5V', '5V': '+5V', '+5': '+5V',
        'GND': 'GND', 'VSS': 'GND', '0': 'GND', 'GROUND': 'GND'}


def _r(*names):
    out = []
    for n in names:
        if isinstance(n, range): out += [f'U{i}' for i in n]
        else: out.append(n)
    return set(out)


SCOPES = {
    'f3': _r('U4', 'U5', 'U6', 'U9', range(10, 22), range(44, 51)),   # encoder, reset, Feature 3, decoder 1
    'f4': _r('U9', range(22, 44), range(51, 58)),                     # reset, Feature 4, decoder 2
}
ANALOG = {'NE555', 'LM358', 'LM339', '5161AS'}
SCOPES['all'] = {ref for ref, part, *_ in INST if part not in ANALOG}
ALL_REFS = {ref for ref, *_ in INST}
# type names that look like an IC; passives, stimulus (LOGICSTATE, DCLOCK) and displays by ref are not matched
IC_LIKE = re.compile(r'^(74|CD4|40\d\d|4\d{3}|NE555|555|LM\d|SN74|HEF|7448|7SEG)', re.I)


def extra_parts(export_parts, scope_name):
    """IC-type parts in the export that do not belong to this scope (leftovers from Rev A, or another sub-circuit)."""
    in_scope = SCOPES[scope_name]
    out = []
    for ref, typ in sorted(export_parts.items()):
        if ref in in_scope or not IC_LIKE.search(typ or ''):
            continue
        why = (f'not in the Rev B netlist' if ref not in ALL_REFS
               else f'belongs to another sub-circuit (not in scope {scope_name})')
        out.append(f'EXTRA PART {ref} ({typ}): {why}; delete it from the Rev B project')
    return out


def expected(scope):
    """{(ref, pin): net} for in-scope parts; nets normalised (aliases, '*' stripped)."""
    parts, pins = {}, {}
    for ref, part, sh, title, nets in INST:
        if ref not in scope: continue
        parts[ref] = part
        for p, n in nets.items():
            n = n.rstrip('*')
            pins[(ref, p)] = ALIASES.get(n, n)
    return parts, pins


# ---------------------------------------------------------------- parsers
def parse(text):
    """-> (parts {ref: value}, conns {(ref, pin): netname})"""
    if re.search(r'^\s*\[', text, re.M) and re.search(r'^\s*\(', text, re.M):
        return parse_tango(text)
    return parse_csv(text)


def parse_tango(text):
    parts, conns = {}, {}
    lines = [l.strip() for l in text.splitlines()]
    i = 0
    while i < len(lines):
        l = lines[i]
        if l == '[':
            j = lines.index(']', i)
            body = [x for x in lines[i + 1:j]]
            if body:
                parts[body[0].upper()] = (body[2] if len(body) > 2 else body[-1]).upper()
            i = j + 1
        elif l == '(':
            j = lines.index(')', i)
            body = [x for x in lines[i + 1:j] if x]
            if body:
                net = body[0]
                for node in body[1:]:
                    m = re.match(r'^(.+?)[-.,:](\w+)$', node)
                    if m: conns[(m.group(1).upper(), _pin(m.group(2)))] = net
            i = j + 1
        else:
            i += 1
    return parts, conns


def parse_csv(text):
    parts, conns = {}, {}
    for l in text.splitlines():
        f = [x.strip() for x in l.split(',')]
        if len(f) < 3 or f[0].lower() == 'ref' or l.lstrip().startswith('#'): continue
        conns[(f[0].upper(), _pin(f[1]))] = f[2]
        parts.setdefault(f[0].upper(), f[3].upper() if len(f) > 3 else '')
    return parts, conns


def _pin(p):
    return int(p) if str(p).isdigit() else p


# ---------------------------------------------------------------- comparison
def compare(export_parts, export_conns, scope_name):
    scope = SCOPES[scope_name]
    parts, exp = expected(scope)
    problems, warnings = [], []

    for ref, part in sorted(parts.items(), key=lambda x: int(x[0][1:])):
        if ref not in export_parts and not any(r == ref for r, _ in export_conns):
            problems.append(f'MISSING PART {ref} ({part})')
        elif export_parts.get(ref) and part.upper() not in export_parts[ref]:
            warnings.append(f'PART TYPE {ref}: netlist {part}, export {export_parts[ref]}')

    def rail_of(netname):
        return RAIL.get(netname.strip().upper().lstrip('$'))

    # group in-scope pins by expected net and by actual net
    by_exp = collections.defaultdict(set)
    for k, n in exp.items(): by_exp[n].add(k)
    actual = {k: v for k, v in export_conns.items() if k[0] in scope}
    by_act = collections.defaultdict(set)
    for k, n in actual.items(): by_act[n].add(k)

    def fmt(keys):
        return ' '.join(f'{r}.{p}' for r, p in sorted(keys, key=lambda k: (int(k[0][1:]), str(k[1]))))

    power_pins = {(ref, p) for ref, part in parts.items() if part in POWER for p in POWER[part]}

    for net, keys in sorted(by_exp.items()):
        keys = {k for k in keys if k[0] in export_parts or any(r == k[0] for r, _ in export_conns)}
        if not keys: continue
        if net in ('+5V', 'GND'):
            for k in sorted(keys):
                if k not in actual:
                    if k not in power_pins: problems.append(f'OPEN {k[0]}.{k[1]} must be tied to {net}')
                elif rail_of(actual[k]) != net:
                    problems.append(f'RAIL {k[0]}.{k[1]} must be {net}, is on net "{actual[k]}"')
            continue
        if net == 'NC':
            for k in keys:
                if k in actual and len(by_act[actual[k]] - {k}) > 0 and rail_of(actual[k]) is None:
                    problems.append(f'NC {k[0]}.{k[1]} must be unconnected, is on "{actual[k]}" with {fmt(by_act[actual[k]] - {k})}')
            continue
        present = {k for k in keys if k in actual}
        if len(keys) >= 2:
            groups = collections.defaultdict(set)
            for k in present: groups[actual[k]].add(k)
            missing = keys - present
            if missing or len(groups) > 1:
                desc = '; '.join(f'"{g}": {fmt(v)}' for g, v in groups.items())
                problems.append(f'OPEN net {net}: ' + (f'unconnected {fmt(missing)}; ' if missing else '') + f'found {desc}')
        for k in present:
            act = actual[k]
            if rail_of(act):
                problems.append(f'RAIL {k[0]}.{k[1]} (net {net}) is tied to {rail_of(act)}')
                continue
            others = {o for o in by_act[act] if exp.get(o) not in (net, None)}
            if others:
                problems.append(f'SHORT net {net} ({k[0]}.{k[1]}) joined with {fmt(others)} '
                                f'[{", ".join(sorted({exp[o] for o in others}))}]')
                break
    problems += extra_parts(export_parts, scope_name)
    return sorted(set(problems)), warnings


def report(problems, warnings):
    for w in warnings: print('  warning:', w)
    for p in problems: print('  ', p)
    print('RESULT:', 'MATCH' if not problems else f'{len(problems)} PROBLEM(S)')
    return 0 if not problems else 1


# ---------------------------------------------------------------- self-test
def to_tango(parts, pins):
    """Write an 'ideal' Tango export of the expected netlist (power pins included as VCC/GND)."""
    out = []
    for ref, part in parts.items(): out += ['[', ref, 'DIL', part, ']']
    nets = collections.defaultdict(list)
    for (ref, p), n in pins.items():
        if n == 'NC': continue
        nets[{'+5V': 'VCC', 'GND': 'GND'}.get(n, n)].append(f'{ref}-{p}')
    for n, nodes in nets.items(): out += ['(', n] + nodes + [')']
    return '\n'.join(out) + '\n'


def selftest():
    ok = True
    for sc in ('f3', 'f4', 'all'):
        parts, pins = expected(SCOPES[sc])
        p, c = parse(to_tango(parts, pins))
        probs, _ = compare(p, c, sc)
        print(f'[{sc}] perfect export ->', 'MATCH' if not probs else probs[:3]); ok &= not probs

    parts, pins = expected(SCOPES['f4'])
    cases = {
        'swap U27 pin 3 (G3) with U27 pin 1 (P3)': lambda d: d.update({('U27', 3): d[('U27', 1)], ('U27', 1): d[('U27', 3)]}),
        'U41 PRE/CLR swapped (no +8 preset)': lambda d: d.update({('U41', 10): '+5V', ('U41', 13): 'RSTn_C'}),
        'U37 pin 13 carry-in to GND': lambda d: d.update({('U37', 13): 'GND'}),
        'delay line U32 SER from wrong chain (XD1)': lambda d: d.update({('U32', 14): 'XD1'}),
        'U30 pin 15 (F5) left open': lambda d: d.pop(('U30', 15)),
        'U36 QH\' (XO0) shorted onto XO1': lambda d: d.update({('U36', 9): 'XO1'}),
        'part U25 missing': lambda d: [d.pop(k) for k in [k for k in d if k[0] == 'U25']],
    }
    for name, mutate in cases.items():
        d = dict(pins); mutate(d)
        pp = {r: v for r, v in parts.items() if any(k[0] == r for k in d)}
        p, c = parse(to_tango(pp, d))
        probs, _ = compare(p, c, 'f4')
        caught = bool(probs)
        print(f'[f4] {name:45s} ->', 'caught: ' + probs[0] if caught else 'NOT CAUGHT'); ok &= caught

    # leftovers must be flagged: Rev A parts, and a stray 555 in the F3 project
    extra_cases = {
        'leftover 4082 (Rev A count detect), U60': ('f3', 'U60', '4082'),
        'leftover 7SEG-BCD display part, U61': ('f3', 'U61', '7SEG-BCD-BLUE'),
        'leftover 7448 decoder, U62': ('f4', 'U62', '7448'),
        'stray NE555 U7 in F3 (CLK_S should be a DCLOCK)': ('f3', 'U7', 'NE555'),
    }
    for name, (sc, ref, typ) in extra_cases.items():
        parts, pins = expected(SCOPES[sc])
        pp = {**parts, ref: typ}
        p, c = parse(to_tango(pp, pins))
        probs, _ = compare(p, c, sc)
        caught = any(x.startswith(f'EXTRA PART {ref} ') for x in probs)
        print(f'[{sc}] {name:50s} ->', 'caught' if caught else 'NOT CAUGHT'); ok &= caught

    # CSV format
    parts, pins = expected(SCOPES['f4'])
    csv = 'ref,pin,net\n' + '\n'.join(f'{r},{p},{n}' for (r, p), n in pins.items() if n != 'NC')
    p, c = parse(csv)
    probs, _ = compare({**p, **{r: v for r, v in parts.items()}}, c, 'f4')
    print('[f4] CSV perfect export ->', 'MATCH' if not probs else probs[:3]); ok &= not probs
    print('SELFTEST:', 'PASS' if ok else 'FAIL')
    return 0 if ok else 1


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('export', nargs='?', help='Proteus netlist export (Tango or CSV)')
    ap.add_argument('--scope', choices=sorted(SCOPES), default='all')
    ap.add_argument('--selftest', action='store_true')
    a = ap.parse_args(argv)
    if a.selftest: return selftest()
    if not a.export: ap.error('give an export file or --selftest')
    with open(a.export, encoding='utf-8', errors='replace') as f:
        p, c = parse(f.read())
    print(f'{os.path.basename(a.export)}: {len(p)} parts, {len(c)} pin connections; scope {a.scope} '
          f'({len(SCOPES[a.scope])} netlist parts)')
    return report(*compare(p, c, a.scope))


if __name__ == '__main__':
    sys.exit(main())
