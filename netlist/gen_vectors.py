"""Generate Proteus test vectors (stimulus + expected displays) from the gate-level simulator.

The scenarios are the same ones `alii_sim.py` checks. Every input change the simulator makes is recorded with
the clock tick it happens after, so the Proteus stimulus is exactly what the simulator saw.

Timing convention (both clocks): DCLOCK starts LOW, rising edge k (k = 1, 2, ...) at (k - 0.5) * T, falling edge at k * T.
An input change recorded "after tick k" is placed at k * T + T/4, i.e. in the LOW half, well away from both edges.

Outputs (default folder: rev_b_simulations/vectors/):
  f3_stimulus.csv   time, tick, C1..C7, BYP_n, POR_S          Feature 3 (+ encoder, Display 1, DP)
  f3_expected.csv   time, tick, D1, DP(WAIT)  - one row per change of the displayed value
  f3_checkpoints.md the pass/fail checkpoints, with times
  f4_stimulus.csv   time, tick, C1..C7, POR_A                 Feature 4 (+ Display 2), ticks = CLK_555A
  f4_expected.csv   time, tick, block, D2 - one row per change
  f4_checkpoints.md
  *_pattern.txt     same stimulus as one bit-string per row (C7..C1 [BYP_n|POR_A]) for a pattern generator

Usage:  python netlist/gen_vectors.py [--ts 70.3e-6] [--ta 721e-6] [--out DIR]
        (defaults = LTspice fast-demo periods of U7 and U8 at minimum pot)
"""
import argparse, os, random, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from alii_sim import Sim, shown, ref_model  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_OUT = os.path.join(HERE, '..', 'rev_b_simulations', 'vectors')


class Rec(Sim):
    """Sim that counts rising edges of one clock and logs input changes and display changes."""

    def __init__(self, clk, inputs, watch):
        super().__init__()
        self.clk, self.inputs, self.watch = clk, inputs, watch
        self.tick = 0
        self.stim, self.exp = [], []
        self._last_in, self._last_out = None, None

    def drive(self, **kw):
        rising = self.clk in kw and kw[self.clk] == 1 and self.g(self.clk) == 0
        super().drive(**kw)
        if rising:
            self.tick += 1
        if self.clk not in kw:          # an input change (not a clock edge): log the full input vector
            vec = tuple(self.g(n) for n in self.inputs)
            if vec != self._last_in:
                self.stim.append((self.tick, vec)); self._last_in = vec
        if self.g(self.clk) == 0:       # outputs are only defined/compared while the clock is LOW
            out = tuple(w(self) for _, w in self.watch)
            if out != self._last_out:
                self.exp.append((self.tick, out)); self._last_out = out


C_NETS = [f'C{i}' for i in range(1, 8)]


def ticks_s(s, n):
    for _ in range(n): s.drive(CLK_S=1); s.drive(CLK_S=0)


def half_a(s):  # 8 prescaler ticks = one CLK_A edge (same as alii_sim.half)
    for _ in range(8): s.drive(CLK_555A=1); s.drive(CLK_555A=0)


def feature3():
    s = Rec('CLK_S', C_NETS + ['BYP_n', 'POR_S'],
            [('D1', lambda s: shown(s, 'D1')), ('DP', lambda s: s.g('WAIT'))])
    cps = []

    def cp(what, d1, dp=None):
        got_d1, got_dp = shown(s, 'D1'), s.g('WAIT')
        ok = got_d1 == d1 and (dp is None or got_dp == dp)
        cps.append((s.tick, what, d1, dp, ok))
        if not ok: raise SystemExit(f'self-check failed at tick {s.tick}: {what}: D1={got_d1} DP={got_dp}')

    s.drive(POR_S=0, POR_A=1, BYP_n=1, CLK_S=0, CLK_555A=0); s.level(0); s.drive(POR_S=1)
    s.level(3); ticks_s(s, 4100); cp('settles to 3 after 4096 equal ticks, DP off', 3, 0)
    s.level(6); ticks_s(s, 300); cp('300-tick jump to 6 ignored, DP on (waiting)', 3, 1)
    s.level(3); ticks_s(s, 4100); cp('back at 3, DP off', 3, 0)
    s.level(5); ticks_s(s, 4000); cp('level 5 NOT yet shown after 4000 ticks', 3)
    ticks_s(s, 120); cp('level 5 shown after ~4097 ticks', 5)
    s.drive(BYP_n=0); s.level(1); ticks_s(s, 2); cp('bypass ON: follows input within 2 ticks, DP off', 1, 0)
    for k in range(8):
        s.level(k); ticks_s(s, 2); cp(f'decoder digit {k} (bypass on)', k)
    return s, cps


def feature4():
    s = Rec('CLK_555A', C_NETS + ['POR_A'],
            [('D2', lambda s: shown(s, 'D2'))])
    s.block = 0
    s.drive(POR_S=1, POR_A=0, BYP_n=1, CLK_S=0, CLK_555A=0); s.level(0); s.drive(POR_A=1)
    random.seed(7); samples, got, cps = [], [], []
    lvl = 2.0
    for blk in range(40):                       # identical stimulus to alii_sim.main()
        if blk == 18: lvl = 6.0
        xs = [min(7, max(0, round(lvl + random.gauss(0, 1.3)))) for _ in range(16)]
        for k in range(16):
            if k < 15: s.level(xs[k])
            half_a(s)
            if k == 14: s.level(xs[15])
            half_a(s)
        samples += xs
        got.append(shown(s, 'D2'))
        cps.append((s.tick, f'end of block {blk + 1}', got[-1], None, True))
    exp = ref_model(samples)
    if got != exp: raise SystemExit(f'self-check failed: Feature 4 got {got} expected {exp}')
    s.drive(POR_A=0); s.drive(POR_A=1)
    ok = shown(s, 'D2') == 0
    cps.append((s.tick, 'AVG RESET -> Display 2 = 0 (S preset to 8)', 0, None, ok))
    if not ok: raise SystemExit('self-check failed: AVG RESET')
    return s, cps, exp


def t_of(tick, T, j=0):
    """Time of the j-th event after `tick`: inside the LOW half (kT .. kT+T/2), T/8 + j*T/32."""
    if j > 10: raise ValueError('too many input changes inside one clock period')
    return tick * T + T / 8 + j * T / 32


def spread(rows):
    """[(tick, vec)] -> [(tick, j, vec)], j = index of the event within the same tick."""
    out, prev, j = [], None, 0
    for k, v in rows:
        j = j + 1 if k == prev else 0
        out.append((k, j, v)); prev = k
    return out


def write_csv(path, header, rows):
    with open(path, 'w', newline='\n', encoding='utf-8') as f:
        f.write(','.join(header) + '\n')
        for r in rows: f.write(','.join(str(x) for x in r) + '\n')


def emit(name, s, T, cps, out, clk_label, extra=''):
    in_names = s.inputs
    stim = spread(s.stim)
    write_csv(os.path.join(out, f'{name}_stimulus.csv'), ['time_s', 'after_tick'] + in_names,
              [(f'{t_of(k, T, j):.7g}', k) + v for k, j, v in stim])
    with open(os.path.join(out, f'{name}_pattern.txt'), 'w', newline='\n', encoding='utf-8') as f:
        f.write(f'# {name}: one row per input change. Columns: time_s  bits ({" ".join(reversed(in_names))}, MSB first)\n')
        for k, j, v in stim:
            f.write(f'{t_of(k, T, j):.7g} {"".join(str(b) for b in reversed(v))}\n')
    # expected values are read late in the LOW half (kT + 7T/16), after any input change of that tick has settled
    write_csv(os.path.join(out, f'{name}_expected.csv'), ['read_at_s', 'after_tick'] + [n for n, _ in s.watch],
              [(f'{k * T + 7 * T / 16:.7g}', k) + o for k, o in s.exp])
    with open(os.path.join(out, f'{name}_checkpoints.md'), 'w', newline='\n', encoding='utf-8') as f:
        f.write(f'# {name.upper()} checkpoints (clock {clk_label}, T = {T * 1e6:.4g} us)\n\n{extra}')
        f.write('Clock: DCLOCK starting LOW, rising edges at (k-0.5)T. Read the display at the time shown '
                '(late in the LOW half after tick k).\n\n')
        f.write('| after tick | read at (s) | check | expected display | expected DP |\n|---|---|---|---|---|\n')
        for k, what, d, dp, ok in cps:
            f.write(f'| {k} | {k * T + 7 * T / 16:.7g} | {what} | {d} | {"-" if dp is None else dp} |\n')
    return len(s.stim), len(s.exp)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--ts', type=float, default=70.3e-6, help='CLK_S period in s (default: U7 fast-demo, 70.3 us)')
    ap.add_argument('--ta', type=float, default=721e-6, help='CLK_555A period in s (default: U8 fast-demo, 721 us)')
    ap.add_argument('--out', default=DEFAULT_OUT)
    a = ap.parse_args(argv)
    os.makedirs(a.out, exist_ok=True)

    s3, cp3 = feature3()
    n3 = emit('f3', s3, a.ts, cp3, a.out, 'CLK_S')
    s4, cp4, exp = feature4()
    note = f'Expected Display 2 at the end of blocks 1..40: {exp}\n\n'
    n4 = emit('f4', s4, a.ta, cp4, a.out, 'CLK_555A', note)

    print(f'F3: {n3[0]} input changes, {n3[1]} display changes, {s3.tick} CLK_S ticks '
          f'= {s3.tick * a.ts:.4g} s sim time, {len(cp3)} checkpoints OK')
    print(f'F4: {n4[0]} input changes, {n4[1]} display changes, {s4.tick} CLK_555A ticks '
          f'= {s4.tick * a.ta:.4g} s sim time, {len(cp4)} checkpoints OK')
    print('wrote', os.path.normpath(a.out))
    return 0


if __name__ == '__main__':
    sys.exit(main())
