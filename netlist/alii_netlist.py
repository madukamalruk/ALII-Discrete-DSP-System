"""ALII master netlist: single source of truth for the schematic generator and the logic simulator."""

# ---------------------------------------------------------------- part pinouts
# name prefix '~' = active-low (drawn with an overbar)
Q2 = {1: '1A', 2: '1B', 3: '1Y', 4: '2A', 5: '2B', 6: '2Y', 7: 'GND', 8: '3Y', 9: '3A', 10: '3B', 11: '4Y', 12: '4A', 13: '4B', 14: 'VCC'}
HEX = {1: '1A', 2: '1Y', 3: '2A', 4: '2Y', 5: '3A', 6: '3Y', 7: 'GND', 8: '4Y', 9: '4A', 10: '5Y', 11: '5A', 12: '6Y', 13: '6A', 14: 'VCC'}
PARTS = {
    '74LS74': {1: '~1CLR', 2: '1D', 3: '1CLK', 4: '~1PRE', 5: '1Q', 6: '~1Q', 7: 'GND', 8: '~2Q', 9: '2Q', 10: '~2PRE', 11: '2CLK', 12: '2D', 13: '~2CLR', 14: 'VCC'},
    '74LS08': Q2, '74LS32': Q2, '74LS86': Q2, '74HC08': Q2, '74HC32': Q2, '74HC86': Q2,
    '74LS04': HEX, '74HC04': HEX, '74HC14': HEX,
    'CD4075': {1: 'A', 2: 'B', 3: 'D', 4: 'E', 5: 'F', 6: 'K out', 7: 'VSS', 8: 'C', 9: 'J out', 10: 'L out', 11: 'I', 12: 'H', 13: 'G', 14: 'VDD'},
    '74LS161': {1: '~CLR', 2: 'CLK', 3: 'A', 4: 'B', 5: 'C', 6: 'D', 7: 'ENP', 8: 'GND', 9: '~LOAD', 10: 'ENT', 11: 'QD', 12: 'QC', 13: 'QB', 14: 'QA', 15: 'RCO', 16: 'VCC'},
    '74LS83': {1: 'A4', 2: 'S3', 3: 'A3', 4: 'B3', 5: 'VCC', 6: 'S2', 7: 'B2', 8: 'A2', 9: 'S1', 10: 'A1', 11: 'B1', 12: 'GND', 13: 'C0', 14: 'C4', 15: 'S4', 16: 'B4'},
    '74LS273': {1: '~CLR', 2: '1Q', 3: '1D', 4: '2D', 5: '2Q', 6: '3Q', 7: '3D', 8: '4D', 9: '4Q', 10: 'GND', 11: 'CLK', 12: '5Q', 13: '5D', 14: '6D', 15: '6Q', 16: '7Q', 17: '7D', 18: '8D', 19: '8Q', 20: 'VCC'},
    '74HC595': {1: 'QB', 2: 'QC', 3: 'QD', 4: 'QE', 5: 'QF', 6: 'QG', 7: 'QH', 8: 'GND', 9: "QH'", 10: '~SRCLR', 11: 'SRCLK', 12: 'RCLK', 13: '~OE', 14: 'SER', 15: 'QA', 16: 'VCC'},
    'NE555': {1: 'GND', 2: 'TRIG', 3: 'OUT', 4: '~RESET', 5: 'CTRL', 6: 'THR', 7: 'DIS', 8: 'VCC'},
    'LM358': {1: 'OUT1', 2: 'IN1-', 3: 'IN1+', 4: 'GND', 5: 'IN2+', 6: 'IN2-', 7: 'OUT2', 8: 'VCC'},
    'LM339': {1: 'OUT2', 2: 'OUT1', 3: 'VCC', 4: 'IN1-', 5: 'IN1+', 6: 'IN2-', 7: 'IN2+', 8: 'IN3-', 9: 'IN3+', 10: 'IN4-', 11: 'IN4+', 12: 'GND', 13: 'OUT4', 14: 'OUT3'},
    '5161AS': {1: 'e', 2: 'd', 3: 'COM', 4: 'c', 5: 'DP', 6: 'b', 7: 'a', 8: 'COM', 9: 'f', 10: 'g'},
}
POWER = {'74LS74': (14, 7), '74LS08': (14, 7), '74LS32': (14, 7), '74LS86': (14, 7), '74HC08': (14, 7), '74HC32': (14, 7),
         '74HC86': (14, 7), '74LS04': (14, 7), '74HC04': (14, 7), '74HC14': (14, 7), 'CD4075': (14, 7), '74LS161': (16, 8),
         '74LS83': (5, 12), '74LS273': (20, 10), '74HC595': (16, 8), 'NE555': (8, 1), 'LM358': (8, 4), 'LM339': (3, 12)}

INST = []  # (ref, part, sheet, title, {pin: net})


def ic(ref, part, sheet, title, nets):
    nets = dict(nets)
    if part in POWER:
        v, g = POWER[part]
        nets.setdefault(v, '+5V'); nets.setdefault(g, 'GND')
    for p in PARTS[part]:
        nets.setdefault(p, 'NC')
    INST.append((ref, part, sheet, title, nets))


def quad(ref, part, sheet, title, gates):
    """gates: list of up to 4 (a, b, y); missing gates get inputs tied to GND."""
    pins = [(1, 2, 3), (4, 5, 6), (9, 10, 8), (12, 13, 11)]
    n = {}
    for i, (pa, pb, py) in enumerate(pins):
        if i < len(gates) and gates[i]:
            n[pa], n[pb], n[py] = gates[i]
        else:
            n[pa], n[pb], n[py] = 'GND', 'GND', 'NC'
    ic(ref, part, sheet, title, n)


def hexinv(ref, part, sheet, title, gates):
    pins = [(1, 2), (3, 4), (5, 6), (9, 8), (11, 10), (13, 12)]
    n = {}
    for i, (pa, py) in enumerate(pins):
        if i < len(gates) and gates[i]:
            n[pa], n[py] = gates[i]
        else:
            n[pa], n[py] = 'GND', 'NC'
    ic(ref, part, sheet, title, n)


def dff2(ref, sheet, title, a=None, b=None):
    """a/b = (D, CLK, Q, CLRn, PREn) or None (spare: tied off)."""
    n = {}
    for ff, (pc, pd, pk, pp, pq, pqn) in zip((a, b), ((1, 2, 3, 4, 5, 6), (13, 12, 11, 10, 9, 8))):
        if ff:
            d, k, q, c, p = ff
            n.update({pd: d, pk: k, pq: q, pc: c, pp: p, pqn: 'NC'})
        else:
            n.update({pd: 'GND', pk: 'GND', pq: 'NC', pc: '+5V', pp: '+5V', pqn: 'NC'})
    ic(ref, '74LS74', sheet, title, n)


def adder(ref, sheet, title, A, B, c0, S, c4):
    pa, pb, ps = (10, 8, 3, 1), (11, 7, 4, 16), (9, 6, 2, 15)
    n = {13: c0, 14: c4}
    for i in range(4):
        n[pa[i]], n[pb[i]], n[ps[i]] = A[i], B[i], S[i]
    ic(ref, '74LS83', sheet, title, n)


def counter161(ref, sheet, title, clk, clr, enp, ent, rco, q=('NC',) * 4):
    ic(ref, '74LS161', sheet, title, {1: clr, 2: clk, 3: 'GND', 4: 'GND', 5: 'GND', 6: 'GND', 7: enp, 9: '+5V', 10: ent,
                                       14: q[0], 13: q[1], 12: q[2], 11: q[3], 15: rco})


# ---------------------------------------------------------------- Sheet 2 : analog front end + flash ADC
ic('U1', 'LM358', 2, 'Buffer + Sallen-Key', {1: 'V_FILT', 2: 'V_FILT', 3: 'N_Y', 5: 'V_RC', 6: 'V_BUF', 7: 'V_BUF'})
ic('U2', 'LM339', 2, 'Comparators 1-4', {2: 'C1', 4: 'VTH1', 5: 'IP1', 1: 'C2', 6: 'VTH2', 7: 'IP2', 14: 'C3', 8: 'VTH3', 9: 'IP3', 13: 'C4', 10: 'VTH4', 11: 'IP4'})
ic('U3', 'LM339', 2, 'Comparators 5-7', {2: 'C5', 4: 'VTH5', 5: 'IP5', 1: 'C6', 6: 'VTH6', 7: 'IP6', 14: 'C7', 8: 'VTH7', 9: 'IP7', 13: 'NC', 10: 'VTH7', 11: 'GND'})

# ---------------------------------------------------------------- Sheet 3 : encoder, clocks, reset
hexinv('U4', '74HC04', 3, 'Encoder NOT + DP + bypass', [('C2', 'nC2'), ('C4', 'nC4'), ('C6', 'nC6'), ('EN', 'WAIT'), ('BYP_n', 'BYPASS')])
quad('U5', '74HC08', 3, 'Encoder AND', [('C2', 'nC4', 'T1'), ('C5', 'nC6', 'T2'), ('C3', 'nC4', 'T3'), ('C1', 'nC2', 'T4')])
quad('U6', '74HC32', 3, 'Encoder OR', [('C6', 'T1', 'X1'), ('C7', 'T2', 'O1'), ('T3', 'T4', 'O2'), ('O1', 'O2', 'X0')])
ic('U7', 'NE555', 3, 'Stability clock', {2: 'TH_S', 3: 'CLK_S', 4: '+5V', 5: 'CV_S', 6: 'TH_S', 7: 'DIS_S'})
ic('U8', 'NE555', 3, 'Averaging clock', {2: 'TH_A', 3: 'CLK_555A', 4: '+5V', 5: 'CV_A', 6: 'TH_A', 7: 'DIS_A'})
hexinv('U9', '74HC14', 3, 'Reset buffers (Schmitt)', [('POR_S', 'RST_S'), ('RST_S', 'RSTn_A'), ('RST_S', 'RSTn_B'),
                                                     ('POR_A', 'RST_A'), ('RST_A', 'RSTn_C'), ('RST_A', 'RSTn_D')])

# ---------------------------------------------------------------- Sheet 4 : Feature 3 stability hold
dff2('U10', 4, 'Sample reg XS2, XS1', ('X2', 'CLK_S', 'XS2', 'RSTn_A', '+5V'), ('X1', 'CLK_S', 'XS1', 'RSTn_A', '+5V'))
dff2('U11', 4, 'XS0 + previous XP2', ('X0', 'CLK_S', 'XS0', 'RSTn_A', '+5V'), ('XS2', 'CLK_S', 'XP2', 'RSTn_A', '+5V'))
dff2('U12', 4, 'Previous reg XP1, XP0', ('XS1', 'CLK_S', 'XP1', 'RSTn_B', '+5V'), ('XS0', 'CLK_S', 'XP0', 'RSTn_B', '+5V'))
quad('U13', '74LS86', 4, 'Change detector XOR', [('XS2', 'XP2', 'DF2'), ('XS1', 'XP1', 'DF1'), ('XS0', 'XP0', 'DF0')])
ic('U14', 'CD4075', 4, 'DIFF / counter clear / EN', {1: 'DF2', 2: 'DF1', 8: 'DF0', 9: 'DIFF', 3: 'DIFF', 4: 'RST_S', 5: 'GND', 6: 'CLRQ',
                                                    13: 'DONE', 12: 'BYPASS', 11: 'GND', 10: 'EN'})
hexinv('U15', '74LS04', 4, 'Stability NOT', [('CLRQ', 'CNT_CLRn'), ('CLK_S', 'CLK_Sn'), ('DONE', 'DONE_n')])
counter161('U16', 4, 'Hold counter bits 0-3', 'CLK_S', 'CNT_CLRn', 'DONE_n', '+5V', 'RCO_1')
counter161('U17', 4, 'Hold counter bits 4-7', 'CLK_S', 'CNT_CLRn', 'DONE_n', 'RCO_1', 'RCO_2')
counter161('U18', 4, 'Hold counter bits 8-11', 'CLK_S', 'CNT_CLRn', 'DONE_n', 'RCO_2', 'DONE')
quad('U19', '74LS08', 4, 'Display-load clock gate', [('CLK_Sn', 'EN', 'CLK_DISP')])
dff2('U20', 4, 'Display 1 reg D1A, D1B', ('XS2', 'CLK_DISP', 'D1A', 'RSTn_B', '+5V'), ('XS1', 'CLK_DISP', 'D1B', 'RSTn_B', '+5V'))
dff2('U21', 4, 'Display 1 reg D1C', ('XS0', 'CLK_DISP', 'D1C', 'RSTn_B', '+5V'), None)

# ---------------------------------------------------------------- Sheet 5 : Feature 4 cascaded CIC average
counter161('U22', 5, 'Prescaler /16', 'CLK_555A', 'RSTn_D', '+5V', '+5V', 'NC', q=('NC', 'NC', 'NC', 'CLK_A'))
counter161('U23', 5, 'Block counter /16', 'CLK_A', 'RSTn_D', '+5V', '+5V', 'BLK_END')
hexinv('U24', '74LS04', 5, 'CIC NOT', [('CLK_A', 'CLK_An'), ('BLK_END', 'BLK_ENDn'), ('XO2', 'XO2n'), ('XO1', 'XO1n'), ('XO0', 'XO0n')])
quad('U25', '74LS08', 5, 'DCLK + dump gating', [('BLK_END', 'CLK_An', 'DCLK'), ('P0', 'BLK_ENDn', 'G0'), ('P1', 'BLK_ENDn', 'G1'), ('P2', 'BLK_ENDn', 'G2')])
quad('U26', '74LS08', 5, 'Dump gating', [('P4', 'BLK_ENDn', 'G4'), ('P5', 'BLK_ENDn', 'G5'), ('P6', 'BLK_ENDn', 'G6')])
quad('U27', '74LS32', 5, '+8 preload (bit 3)', [('P3', 'BLK_END', 'G3')])
adder('U28', 5, 'Block adder low', ('X0', 'X1', 'X2', 'GND'), ('F0', 'F1', 'F2', 'F3'), 'GND', ('P0', 'P1', 'P2', 'P3'), 'CY4')
adder('U29', 5, 'Block adder high', ('GND',) * 4, ('F4', 'F5', 'F6', 'GND'), 'CY4', ('P4', 'P5', 'P6', 'NC'), 'NC')
ic('U30', '74LS273', 5, 'Block accumulator F6..F0', {1: 'RSTn_C', 11: 'CLK_A', 3: 'G0', 2: 'F0', 4: 'G1', 5: 'F1', 7: 'G2', 6: 'F2', 8: 'G3', 9: 'F3',
                                                     13: 'G4', 12: 'F4', 14: 'G5', 15: 'F5', 17: 'G6', 16: 'F6', 18: 'GND', 19: 'NC'})
for ref, ser, out, ttl in (('U31', 'P6', 'XD2', 'bit 2, stages 1-8'), ('U32', 'XD2', 'XO2', 'bit 2, stages 9-16'),
                           ('U33', 'P5', 'XD1', 'bit 1, stages 1-8'), ('U34', 'XD1', 'XO1', 'bit 1, stages 9-16'),
                           ('U35', 'P4', 'XD0', 'bit 0, stages 1-8'), ('U36', 'XD0', 'XO0', 'bit 0, stages 9-16')):
    ic(ref, '74HC595', 5, 'Delay line ' + ttl, {14: ser, 11: 'DCLK', 12: 'DCLK', 13: '+5V', 10: 'RSTn_D', 9: out})
adder('U37', 5, 'Subtract Xnew - Xold', ('P4', 'P5', 'P6', 'GND'), ('XO0n', 'XO1n', 'XO2n', '+5V'), '+5V', ('DD0', 'DD1', 'DD2', 'DD3'), 'NC')
adder('U38', 5, 'Running sum low', ('S0', 'S1', 'S2', 'S3'), ('DD0', 'DD1', 'DD2', 'DD3'), 'GND', ('N0', 'N1', 'N2', 'N3'), 'CYR')
adder('U39', 5, 'Running sum high', ('S4', 'S5', 'S6', 'GND'), ('DD3',) * 4, 'CYR', ('N4', 'N5', 'N6', 'NC'), 'NC')
dff2('U40', 5, 'Running reg S0, S1', ('N0', 'DCLK', 'S0', 'RSTn_C', '+5V'), ('N1', 'DCLK', 'S1', 'RSTn_C', '+5V'))
dff2('U41', 5, 'Running reg S2, S3 (+8)', ('N2', 'DCLK', 'S2', 'RSTn_C', '+5V'), ('N3', 'DCLK', 'S3', '+5V', 'RSTn_C'))
dff2('U42', 5, 'Running reg S4, S5', ('N4', 'DCLK', 'S4', 'RSTn_D', '+5V'), ('N5', 'DCLK', 'S5', 'RSTn_D', '+5V'))
dff2('U43', 5, 'Running reg S6', ('N6', 'DCLK', 'S6', 'RSTn_D', '+5V'), None)


# ---------------------------------------------------------------- Sheet 6 : 7-segment decoders
def decoder(p, A, B, C, refs):
    r = iter(refs)
    hexinv(next(r), '74HC04', 6, p + ' NOT (1)', [(A, p + '_nA'), (B, p + '_nB'), (C, p + '_nC'), (p + '_BxC', p + '_BxCn'), (p + '_P', p + '_a'), (p + '_Q', p + '_d')])
    hexinv(next(r), '74HC04', 6, p + ' NOT (2)', [(p + '_BC', p + '_BCn')])
    quad(next(r), '74HC86', 6, p + ' XOR', [(A, C, p + '_AxC'), (B, C, p + '_BxC'), (A, B, p + '_AxB')])
    quad(next(r), '74HC08', 6, p + ' AND (1)', [(p + '_nB', p + '_AxC', p + '_P'), (A, B, p + '_AB'), (p + '_AB', C, p + '_ABC'), (p + '_nB', p + '_nC', p + '_nBnC')])
    quad(next(r), '74HC08', 6, p + ' AND (2)', [(B, C, p + '_BC'), (A, p + '_BCn', p + '_ABCn'), (p + '_nC', p + '_nAoB', p + '_e'), (B, p + '_nC', p + '_BnC')])
    quad(next(r), '74HC32', 6, p + ' OR (1)', [(p + '_nA', p + '_BxCn', p + '_b'), (A, p + '_nB', p + '_AonB'), (p + '_AonB', C, p + '_c'), (p + '_P', p + '_ABC', p + '_Q')])
    quad(next(r), '74HC32', 6, p + ' OR (2)', [(p + '_nA', B, p + '_nAoB'), (p + '_nBnC', p + '_ABCn', p + '_f'), (p + '_AxB', p + '_BnC', p + '_g')])


decoder('D1', 'D1A', 'D1B', 'D1C', ['U44', 'U45', 'U46', 'U47', 'U48', 'U49', 'U50'])
decoder('D2', 'S6', 'S5', 'S4', ['U51', 'U52', 'U53', 'U54', 'U55', 'U56', 'U57'])
for ds, p, dp in (('DS1', 'D1', 'WAIT'), ('DS2', 'D2', 'NC')):
    INST.append((ds, '5161AS', 6, 'Display ' + p[1] + (' (current level)' if p == 'D1' else ' (average)'),
                 {7: p + '_a*', 6: p + '_b*', 4: p + '_c*', 2: p + '_d*', 1: p + '_e*', 9: p + '_f*', 10: p + '_g*', 5: dp + ('*' if dp != 'NC' else ''), 3: 'GND', 8: 'GND'}))

# nets that cross from an LS (TTL) output into a CMOS/HC input -> 4.7k pull-up to +5V
PULLUPS = {4: ['DF2', 'DF1', 'DF0', 'DONE', 'D1A', 'D1B', 'D1C'], 5: ['P4', 'P5', 'P6', 'DCLK', 'S4', 'S5', 'S6']}
# nets driven by things that are not ICs (comparators are ICs, but the analog / switch nets are drawn as circuits)
EXTERNAL_DRIVERS = {'X2': 'U2 OUT4 (=C4)', 'BYP_n': 'Q1 collector', 'POR_S': 'RC power-on', 'POR_A': 'RC + AVG RESET button',
                    'TH_S': '555 RC', 'TH_A': '555 RC', 'DIS_S': '555 RC', 'DIS_A': '555 RC', 'CV_S': '10 nF', 'CV_A': '10 nF',
                    'V_RC': 'RC pre-filter', 'N_Y': 'Sallen-Key', 'WAIT': 'DP1 via 470R'}
ALIASES = {'X2': 'C4'}  # X2 is the same wire as comparator output C4
