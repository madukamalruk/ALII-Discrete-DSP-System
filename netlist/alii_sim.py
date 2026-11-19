"""Zero-delay logic simulation of the ALII master netlist (digital part) + ERC checks."""
import random, sys, collections
sys.path.insert(0, __import__('os').path.dirname(__file__))
from alii_netlist import INST, PARTS, ALIASES

ALIAS = dict(ALIASES)
def N(n):
    return ALIAS.get(n, n)

# ---------------------------------------------------------------- ERC: drivers / loads
OUTS = {'Q2': [3, 6, 8, 11], 'HEX': [2, 4, 6, 8, 10, 12]}
def out_pins(part):
    if part in ('74LS08', '74LS32', '74LS86', '74HC08', '74HC32', '74HC86'): return OUTS['Q2']
    if part in ('74LS04', '74HC04', '74HC14'): return OUTS['HEX']
    return {'74LS74': [5, 6, 8, 9], 'CD4075': [6, 9, 10], '74LS161': [11, 12, 13, 14, 15], '74LS83': [2, 6, 9, 15, 14],
            '74LS273': [2, 5, 6, 9, 12, 15, 16, 19], '74HC595': [1, 2, 3, 4, 5, 6, 7, 9, 15], 'NE555': [3],
            'LM358': [1, 7], 'LM339': [1, 2, 13, 14], '5161AS': []}[part]

def erc():
    """Return a list of ERC problems (empty list = clean)."""
    drivers, loads = collections.defaultdict(list), collections.defaultdict(list)
    for ref, part, sh, t, nets in INST:
        outs = out_pins(part)
        for p, n in nets.items():
            if n in ('NC', '+5V', 'GND'): continue
            n = N(n.rstrip('*'))
            (drivers if p in outs else loads)[n].append(f'{ref}.{p}')
    ANALOG_OR_EXT = {'V_FILT', 'V_RC', 'V_BUF', 'N_Y', 'TH_S', 'TH_A', 'DIS_S', 'DIS_A', 'CV_S', 'CV_A', 'POR_S', 'POR_A', 'BYP_n'} | {f'IP{i}' for i in range(1, 8)} | {f'VTH{i}' for i in range(1, 8)}
    problems = []
    for n in sorted(set(drivers) | set(loads)):
        if len(drivers[n]) > 1: problems.append(f'MULTI-DRIVER {n}: {drivers[n]}')
        if not drivers[n] and n not in ANALOG_OR_EXT: problems.append(f'NO DRIVER {n}: loads {loads[n]}')
        if not loads[n] and not n.startswith(('D1_', 'D2_')) and n not in ('WAIT',) and n not in ANALOG_OR_EXT:
            problems.append(f'NO LOAD {n}: driven by {drivers[n]}')
    # P1..P7 clash check: comparator + input nodes are named P1..P7, CIC adder outputs P0..P6 -> must not clash
    clash = [n for n in ('P1', 'P2', 'P3', 'P4', 'P5', 'P6') if drivers[n] and any(l.startswith(('U2.', 'U3.')) for l in loads[n] + drivers[n])]
    if clash: problems.append(f'NAME CLASH comparator input nodes vs CIC sum bits: {clash}')
    return problems


# ---------------------------------------------------------------- simulator
class Sim:
    def __init__(s):
        s.v = collections.defaultdict(int); s.v['+5V'] = 1
        s.st = {}
        for ref, part, sh, t, nets in INST:
            if part == '74LS74': s.st[ref] = [0, 0]
            if part == '74LS161': s.st[ref] = 0
            if part == '74LS273': s.st[ref] = [0] * 8
            if part == '74HC595': s.st[ref] = [0] * 8
    def g(s, n):
        n = N(n)
        return 1 if n == '+5V' else 0 if n in ('GND', 'NC') else s.v[n]
    def put(s, n, val):
        if n == 'NC': return False
        n = N(n)
        if s.v[n] != val: s.v[n] = val; return True
        return False
    def comb(s):
        ch = False
        for ref, part, sh, t, nets in INST:
            G = lambda p: s.g(nets[p])
            if part in ('74LS08', '74HC08', '74LS32', '74HC32', '74LS86', '74HC86'):
                f = {'08': lambda a, b: a & b, '32': lambda a, b: a | b, '86': lambda a, b: a ^ b}[part[-2:]]
                for a, b, y in ((1, 2, 3), (4, 5, 6), (9, 10, 8), (12, 13, 11)):
                    ch |= s.put(nets[y], f(G(a), G(b)))
            elif part in ('74LS04', '74HC04', '74HC14'):
                for a, y in ((1, 2), (3, 4), (5, 6), (9, 8), (11, 10), (13, 12)):
                    ch |= s.put(nets[y], 1 - G(a))
            elif part == 'CD4075':
                ch |= s.put(nets[9], G(1) | G(2) | G(8)); ch |= s.put(nets[6], G(3) | G(4) | G(5)); ch |= s.put(nets[10], G(11) | G(12) | G(13))
            elif part == '74LS83':
                a = sum(G(p) << i for i, p in enumerate((10, 8, 3, 1))); b = sum(G(p) << i for i, p in enumerate((11, 7, 4, 16)))
                r = a + b + G(13)
                for i, p in enumerate((9, 6, 2, 15)): ch |= s.put(nets[p], (r >> i) & 1)
                ch |= s.put(nets[14], (r >> 4) & 1)
            elif part == '74LS74':
                st = s.st[ref]
                for k, (pc, pp, pq, pqn) in enumerate(((1, 4, 5, 6), (13, 10, 9, 8))):
                    if not G(pc): st[k] = 0
                    if not G(pp): st[k] = 1
                    ch |= s.put(nets[pq], st[k]); ch |= s.put(nets[pqn], 1 - st[k])
            elif part == '74LS161':
                if not G(1): s.st[ref] = 0
                c = s.st[ref]
                for i, p in enumerate((14, 13, 12, 11)): ch |= s.put(nets[p], (c >> i) & 1)
                ch |= s.put(nets[15], int(c == 15 and G(10)))
            elif part == '74LS273':
                if not G(1): s.st[ref] = [0] * 8
                for i, p in enumerate((2, 5, 6, 9, 12, 15, 16, 19)): ch |= s.put(nets[p], s.st[ref][i])
            elif part == '74HC595':
                if not G(10): s.st[ref] = [0] * 8
                ch |= s.put(nets[9], s.st[ref][7])
        return ch
    def settle(s):
        for _ in range(60):
            if not s.comb(): return
        raise RuntimeError('combinational loop / oscillation')
    def edges(s, pre):
        """apply rising edges seen between snapshot `pre` and now, using pre-edge data."""
        P = lambda n: (1 if N(n) == '+5V' else 0 if N(n) in ('GND', 'NC') else pre.get(N(n), 0))
        R = lambda n: P(n) == 0 and s.g(n) == 1
        hit = False
        for ref, part, sh, t, nets in INST:
            if part == '74LS74':
                for k, (pd, pk, pc, pp) in enumerate(((2, 3, 1, 4), (12, 11, 13, 10))):
                    if R(nets[pk]) and s.g(nets[pc]) and s.g(nets[pp]): s.st[ref][k] = P(nets[pd]); hit = True
            elif part == '74LS161':
                if R(nets[2]) and s.g(nets[1]) and P(nets[7]) and P(nets[10]): s.st[ref] = (s.st[ref] + 1) & 15; hit = True
            elif part == '74LS273':
                if R(nets[11]) and s.g(nets[1]): s.st[ref] = [P(nets[p]) for p in (3, 4, 7, 8, 13, 14, 17, 18)]; hit = True
            elif part == '74HC595':
                if R(nets[11]) and s.g(nets[10]): s.st[ref] = [P(nets[14])] + s.st[ref][:7]; hit = True
        return hit
    def drive(s, **kw):
        pre = dict(s.v)
        for k, val in kw.items(): s.v[k] = val
        s.settle()
        for depth in range(5):
            if not s.edges(pre): return
            if depth >= 1: s.secondary += 1
            pre = dict(s.v); s.settle()
        raise RuntimeError('edge cascade')
    secondary = 0
    def level(s, k):
        s.drive(**{f'C{i}': int(i <= k) for i in range(1, 8)})
    def word(s, *nets):
        return sum(s.g(n) << i for i, n in enumerate(reversed(nets)))

SEG = {0: 'abcdef', 1: 'bc', 2: 'abdeg', 3: 'abcdg', 4: 'bcfg', 5: 'acdfg', 6: 'acdefg', 7: 'abc'}
def shown(s, p):
    on = ''.join(x for x in 'abcdefg' if s.g(f'{p}_{x}'))
    return next((d for d, v in SEG.items() if v == on), 'BAD:' + on)

fails = 0
def check(cond, msg):
    global fails
    if not cond: fails += 1; print('  FAIL', msg)

# ---- stimulus helpers (shared with gen_vectors.py)
def tick_s(s, n=1):
    for _ in range(n): s.drive(CLK_S=1); s.drive(CLK_S=0)
def ref_model(samples):
    """16-sample blocks (+8 except the very first block after reset, because 74LS273 clears to 0),
    sliding sum of last 16 blocks with +8 preload, floor /16."""
    blocks = [(sum(samples[i:i + 16]) + (8 if i else 0)) // 16 for i in range(0, len(samples) - 15, 16)]
    return [(8 + sum(blocks[max(0, j - 15):j + 1])) // 16 for j in range(len(blocks))]
def half(s):  # 8 prescaler ticks = one CLK_A edge
    for _ in range(8): s.drive(CLK_555A=1); s.drive(CLK_555A=0)

def main():
    """Run ERC + all functional checks; print RESULT line. Returns number of failures."""
    problems = erc()
    print('ERC:', 'clean' if not problems else '\n  ' + '\n  '.join(problems))
    # ---- encoder
    s = Sim(); s.drive(POR_S=0, POR_A=0, BYP_n=1, CLK_S=0, CLK_555A=0); s.drive(POR_S=1, POR_A=1)
    for k in range(8):
        s.level(k); check(s.word('C4', 'X1', 'X0') == k, f'encoder level {k}')
    print('encoder: done')

    # ---- stability (Feature 3)
    s = Sim(); s.drive(POR_S=0, POR_A=1, BYP_n=1, CLK_S=0, CLK_555A=0); s.level(0); s.drive(POR_S=1)
    s.level(3); tick_s(s, 4100)
    check(shown(s, 'D1') == 3 and s.g('WAIT') == 0, f'stab: settles to 3 (shows {shown(s,"D1")}, WAIT={s.g("WAIT")})')
    s.level(6); tick_s(s, 300)
    check(shown(s, 'D1') == 3 and s.g('WAIT') == 1, 'stab: transient to 6 for 300 ticks must be ignored, DP on')
    s.level(3); tick_s(s, 4100)
    check(shown(s, 'D1') == 3 and s.g('WAIT') == 0, 'stab: back to 3, DP off')
    s.level(5); tick_s(s, 4000)
    check(shown(s, 'D1') == 3, 'stab: 5 not yet accepted after 4000 ticks')
    tick_s(s, 120)
    check(shown(s, 'D1') == 5, f'stab: 5 accepted after ~4097 ticks (shows {shown(s,"D1")})')
    s.drive(BYP_n=0)  # stability OFF
    s.level(1); tick_s(s, 2)
    check(shown(s, 'D1') == 1 and s.g('WAIT') == 0, 'stab: bypass follows input within 2 ticks')
    for k in range(8):
        s.level(k); tick_s(s, 2); check(shown(s, 'D1') == k, f'display-1 decoder digit {k}')
    print('stability: done, secondary edges =', s.secondary)

    # ---- averaging (Feature 4)
    s = Sim(); s.drive(POR_S=1, POR_A=0, BYP_n=1, CLK_S=0, CLK_555A=0); s.level(0); s.drive(POR_A=1)
    random.seed(7); samples, got = [], []
    lvl = 2.0
    for blk in range(40):
        if blk == 18: lvl = 6.0
        xs = [min(7, max(0, round(lvl + random.gauss(0, 1.3)))) for _ in range(16)]
        for k in range(16):
            if k < 15: s.level(xs[k])
            half(s)                       # CLK_A rising: accumulate (k<15) or dump (k==15)
            if k == 14: s.level(xs[15])   # 16th sample is taken by DCLK at the next CLK_A falling edge
            half(s)
        samples += xs
        got.append(shown(s, 'D2'))
    exp = ref_model(samples)
    print('avg exp ', exp); print('avg got ', got)
    check(got == exp, 'Feature 4 output must equal the reference CIC model at every block')
    s.drive(POR_A=0); s.drive(POR_A=1)
    check(shown(s, 'D2') == 0 and s.word('S6', 'S5', 'S4', 'S3', 'S2', 'S1', 'S0') == 8, 'AVG RESET -> display 0, running sum preset to 8')
    for k in range(8):   # display-2 decoder: force S6..S4 through the register state
        s.st['U42'] = [k & 1, (k >> 1) & 1]; s.st['U43'] = [(k >> 2) & 1, 0]; s.settle()
        check(shown(s, 'D2') == k, f'display-2 decoder digit {k}')
    print('averaging: done, secondary edges =', s.secondary)
    print('RESULT:', 'ALL PASS' if fails == 0 else f'{fails} FAIL(S)')
    return fails + len(problems)


if __name__ == '__main__':
    sys.exit(1 if main() else 0)
