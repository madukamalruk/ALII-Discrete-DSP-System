"""Generate ALII_Master_Schematic.tex from alii_netlist.py (6 sheets, A3 landscape, circuitikz)."""
import os, sys, collections, datetime
sys.path.insert(0, os.path.dirname(__file__))
from alii_netlist import INST, PARTS, PULLUPS

OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'ALII_Master_Schematic.tex')
PULL = {n for v in PULLUPS.values() for n in v}
W, H = 40.4, 28.0            # drawing area (cm)
PITCH, BOXW, STUB = 0.40, 2.1, 0.30
F_PIN = r'\fontsize{5.6}{6.2}\selectfont'
F_NUM = r'\fontsize{4.6}{5}\selectfont'
F_TXT = r'\fontsize{7.4}{8.8}\selectfont'


def esc(s):
    return s.replace('_', r'\_').replace('&', r'\&').replace('%', r'\%').replace('#', r'\#')


def pinname(n):
    if n.startswith('~'):
        return r'$\overline{\mbox{' + esc(n[1:]) + r'}}$'
    return esc(n)


def netlabel(n):
    if n == '+5V':
        return r'\textcolor{vcc}{+5V}'
    if n in ('GND',):
        return r'\textcolor{gndc}{GND}'
    if n == 'NC':
        return r'\textcolor{black!35}{n.c.}'
    via = n.endswith('*')
    n0 = n.rstrip('*')
    t = esc(n0)
    if n0 in PULL:
        t += r'$^{\dagger}$'
    if via:
        t = t + r'\,\textcolor{black!55}{(via R)}'
    return r'\textcolor{net}{' + t + '}'


def ic_box(ref, part, title, nets, x, y):
    """top-left corner of the pin area at (x, y). Returns (tikz, height)."""
    pins = PARTS[part]
    n = len(pins)
    half = n // 2
    h = half * PITCH + 0.25
    o = []
    o.append(rf'\node[font=\fontsize{{7}}{{8}}\selectfont\bfseries, anchor=south] at ({x + BOXW / 2:.3f},{y + 0.30:.3f}) {{{ref}\ \textmd{{{esc(part)}}}}};')
    o.append(rf'\node[font=\fontsize{{5.6}}{{6.4}}\selectfont\itshape, text=black!70, anchor=south] at ({x + BOXW / 2:.3f},{y + 0.02:.3f}) {{{esc(title)}}};')
    o.append(rf'\draw[icbox] ({x:.3f},{y:.3f}) rectangle ({x + BOXW:.3f},{y - h:.3f});')
    o.append(rf'\fill[black!45] ({x + BOXW / 2:.3f},{y:.3f}) circle (0.09);')  # pin-1 notch mark
    for i in range(1, half + 1):
        yy = y - 0.125 - (i - 0.5) * PITCH
        for pin, side in ((i, -1), (n + 1 - i, 1)):
            bx = x if side < 0 else x + BOXW
            ex = bx + side * STUB
            net = nets[pin]
            col = 'black!35' if net == 'NC' else 'black'
            o.append(rf'\draw[{col}, line width=0.35pt] ({bx:.3f},{yy:.3f}) -- ({ex:.3f},{yy:.3f});')
            o.append(rf'\node[font={F_NUM}, text=black!60, anchor=south] at ({(bx + ex) / 2:.3f},{yy - 0.05:.3f}) {{{pin}}};')
            anc_in, anc_out = ('west', 'east') if side < 0 else ('east', 'west')
            o.append(rf'\node[font={F_PIN}, anchor={anc_in}, inner sep=1.2pt] at ({bx - side * 0.0:.3f},{yy:.3f}) {{{pinname(pins[pin])}}};')
            o.append(rf'\node[font={F_PIN}, anchor={anc_out}, inner sep=1.2pt] at ({ex:.3f},{yy:.3f}) {{{netlabel(net)}}};')
    return '\n'.join(o), h + 0.75


def ic_grid(refs, x0, ytop, ybot, colw=6.3):
    """flow layout: fill columns top-down."""
    by_ref = {r[0]: r for r in INST}
    o, x, y = [], x0, ytop
    for ref in refs:
        _, part, sh, title, nets = by_ref[ref]
        hh = (len(PARTS[part]) // 2) * PITCH + 0.25 + 0.75
        if y - hh < ybot:
            x += colw; y = ytop
        t, hh = ic_box(ref, part, title, nets, x + (colw - BOXW) / 2, y - 0.6)
        o.append(t)
        y -= hh + 0.25
    return '\n'.join(o)


def frame(sheet, title, sub=''):
    return rf'''
\begin{{tikzpicture}}[x=1cm,y=1cm]
\useasboundingbox (0,0) rectangle ({W},{H});
\draw[line width=0.9pt] (0.05,0.05) rectangle ({W - 0.05},{H - 0.05});
\draw[line width=0.3pt] (0.25,0.25) rectangle ({W - 0.25},{H - 0.25});
\node[anchor=north west, font=\fontsize{{14}}{{16}}\selectfont\bfseries] at (0.6,{H - 0.45}) {{Sheet {sheet}: {title}}};
\node[anchor=north west, font=\fontsize{{8}}{{10}}\selectfont, text=black!70] at (0.62,{H - 1.15}) {{{sub}}};
% title block
\draw[line width=0.5pt] ({W - 12.6},0.25) rectangle ({W - 0.25},2.45);
\draw ({W - 12.6},1.55) -- ({W - 0.25},1.55); \draw ({W - 4.2},0.25) -- ({W - 4.2},1.55);
\node[anchor=west, font=\fontsize{{9}}{{11}}\selectfont\bfseries] at ({W - 12.45},2.0) {{ALII -- Ambient Light Intensity Indicator \quad master schematic}};
\node[anchor=west, font=\fontsize{{7}}{{8.4}}\selectfont, align=left] at ({W - 12.45},0.9) {{EE DSP hardware project \textbullet\ no microcontroller, no ADC/DAC IC\\ Logic of sheets 3--6 checked by gate-level netlist simulation}};
\node[font=\fontsize{{12}}{{14}}\selectfont\bfseries] at ({W - 2.22},0.98) {{{sheet} / 6}};
\node[anchor=west, font=\fontsize{{6.5}}{{8}}\selectfont, text=black!60] at ({W - 4.1},1.36) {{Rev B \quad {datetime.date(2026, 11, 16).isoformat()}}};
'''


END = r'\end{tikzpicture}' + '\n\\newpage\n'


def textbox(x, y, w, body, title=None, fill='black!3'):
    t = (r'\textbf{' + title + r'}\\[1pt]') if title else ''
    return rf'\node[draw=black!40, fill={fill}, rounded corners=1.5pt, anchor=north west, text width={w}cm, inner sep=4pt, font={F_TXT}, align=left] at ({x},{y}) {{{t}{body}}};'


# ================================================================ SHEET 1
def bom():
    cnt = collections.OrderedDict()
    for ref, part, sh, t, nets in INST:
        cnt.setdefault(part, []).append(ref)
    fn = {'LM358': 'dual op-amp (buffer + Sallen-Key)', 'LM339': 'quad comparator (flash ADC)', '74HC04': 'hex inverter', '74HC08': 'quad 2-in AND',
          '74HC32': 'quad 2-in OR', '74HC86': 'quad 2-in XOR', 'NE555': 'timer, astable clock', '74HC14': 'hex Schmitt inverter (reset)',
          '74LS74': 'dual D flip-flop', '74LS86': 'quad XOR', 'CD4075': 'triple 3-in OR', '74LS04': 'hex inverter', '74LS161': '4-bit sync. counter',
          '74LS08': 'quad 2-in AND', '74LS32': 'quad 2-in OR', '74LS83': '4-bit full adder', '74LS273': 'octal D flip-flop', '74HC595': '8-bit shift register',
          '5161AS': '7-seg display, common cathode'}

    def rng(refs):
        nums = [int(r[2:]) if r.startswith('DS') else int(r[1:]) for r in refs]
        pre = 'DS' if refs[0].startswith('DS') else 'U'
        out, a = [], nums[0]
        for i in range(1, len(nums) + 1):
            if i == len(nums) or nums[i] != nums[i - 1] + 1:
                out.append(f'{pre}{a}' + (f'--{nums[i - 1]}' if nums[i - 1] != a else ''))
                if i < len(nums): a = nums[i]
        return ', '.join(out)
    rows = [rf'{esc(p)} & {len(r)} & {fn[p]} & {rng(r)}\\' for p, r in cnt.items()]
    ics = sum(len(r) for p, r in cnt.items() if p != '5161AS')
    passive = [
        ('LDR1', '1', 'GL5528 LDR', 'S2'),
        ('R201--R204, R221--R227, R301?', '', '', ''),
    ]
    passive = r'''
LDR1 & 1 & GL5528 light-dependent resistor & S2\\
10\,k$\Omega$ & 13 & R202--R204, R221--R227, R311 (555 RA), R321, R322 (reset) & S2,S3\\
1\,M$\Omega$ & 7 & R231--R237 hysteresis feedback & S2\\
3.3\,k$\Omega$ & 7 & R241--R247 comparator pull-ups & S2\\
Ladder & 8 & 3.9k, 2.2k, 1.5k, 820, 560 ($\times$2), 330, 220 (R211--R218, 1\,\%) & S2\\
4.7\,k$\Omega$ & 15 & R301 (555 RA) + 14 TTL$\rightarrow$CMOS pull-ups $\dagger$ (R401--R407, R501--R507) & S3--S5\\
2.7k, 47k & 1+1 & R302, R312 (555 RB) & S3\\
1\,k$\Omega$ & 3 & R201 (LDR divider), R331, R332 (Q1 base / collector) & S3\\
100\,$\Omega$ & 1 & R323 (button current limit) & S3\\
330\,$\Omega$ / 470\,$\Omega$ & 14 / 1 & R601--R607, R611--R617 segments / R620 DP & S6\\
Pots & 2 & RV301 50\,k lin (hold time), RV311 200\,k lin (average period) & S3\\
1\,$\mu$F film & 3 & C201 (RC pre-filter), C301, C311 (555 normal mode) & S2,S3\\
10\,$\mu$F & 4 & C202, C203 Sallen-Key (X7R/non-polar), C321, C322 power-on reset & S2,S3\\
10\,nF & 4 & C302, C312 (555 fast-demo), C303, C313 (555 CTRL) & S3\\
100\,nF & @ICS@ & C1xx: one per IC at the VCC pin & S1\\
100\,$\mu$F & 2 & C190, C191 bulk, one per breadboard power rail & S1\\
Semis & 3 & Q1 BC547, D321, D322 1N4148 & S3\\
Switches & 4 & SW301, SW311 SPST toggle (fast demo), SW331 SPDT stability on/off, SW321 push button AVG RESET & S3\\
'''.replace('@ICS@', str(ics))
    return rf'''\begin{{tabular}}{{@{{}}l r p{{5.6cm}} l@{{}}}}
\toprule \textbf{{Part}} & \textbf{{Qty}} & \textbf{{Function}} & \textbf{{Refs}}\\ \midrule
{chr(10).join(rows)}
\midrule \multicolumn{{4}}{{@{{}}l}}{{\textbf{{Total: {ics} ICs + 2 displays}}}}\\ \midrule
{passive}\bottomrule
\end{{tabular}}''', ics


def sheet1():
    o = [frame(1, 'System overview, bill of materials, power and conventions',
               'Read this sheet first. Every IC box on sheets 2--6 shows the real DIP pin numbers; wires are joined by net name (same name = same wire).')]
    # block diagram
    B = [('ldr', 2.6, 23.0, r'LDR divider\\GL5528 + 1k', 'S2', 'ana'),
         ('rc', 6.5, 23.0, r'RC pre-filter\\10k / 1$\mu$F, 15.9 Hz', 'S2', 'ana'),
         ('buf', 10.4, 23.0, r'Buffer\\U1B (LM358)', 'S2', 'ana'),
         ('sk', 14.3, 23.0, r'Sallen-Key LPF\\U1A, 1.59 Hz, Q=0.5', 'S2', 'ana'),
         ('adc', 18.6, 23.0, r'Log flash ADC\\7$\times$LM339 + 50 mV hyst.', 'S2', 'ana'),
         ('enc', 22.9, 23.0, r'Encoder\\U4--U6 (gates)', 'S3', 'dig'),
         ('stab', 28.0, 25.3, r'Feature 3: stability hold\\XOR detect + 12-bit counter', 'S4', 'f3'),
         ('cic', 28.0, 20.7, r'Feature 4: 256-sample\\cascaded CIC average', 'S5', 'f4'),
         ('dec1', 33.4, 25.3, r'Decoder 1\\(gates)', 'S6', 'dig'),
         ('dec2', 33.4, 20.7, r'Decoder 2\\(gates)', 'S6', 'dig'),
         ('ds1', 37.4, 25.3, r'DS1\\current level', 'S6', 'out'),
         ('ds2', 37.4, 20.7, r'DS2\\average', 'S6', 'out'),
         ]
    o.append(r'\node[font=\bfseries\fontsize{9}{10}\selectfont, anchor=west] at (0.6,25.9) {Signal flow};')
    for k, x, y, txt, sh, sty in B:
        if not txt: continue
        o.append(rf'\node[blk={sty}] ({k}) at ({x},{y}) {{{txt}\\[-1pt]\textcolor{{black!55}}{{\fontsize{{6}}{{7}}\selectfont {sh}}}}};')
    for a, b in (('ldr', 'rc'), ('rc', 'buf'), ('buf', 'sk'), ('sk', 'adc'), ('adc', 'enc'), ('dec1', 'ds1'), ('dec2', 'ds2'), ('stab', 'dec1'), ('cic', 'dec2')):
        o.append(rf'\draw[sig] ({a}) -- ({b});')
    o.append(r'\draw[sig] (enc.east) -- ++(0.5,0) |- node[pos=0.75, above, font=\fontsize{6}{7}\selectfont]{X2..X0} (stab.west);')
    o.append(r'\draw[sig] (enc.east) -- ++(0.5,0) |- (cic.west);')
    o.append(r'\node[blk=clk] (c1) at (28.0,17.6) {U7 555 (pot RV301)\\ $\rightarrow$ CLK\_S, 7--76 ms};')
    o.append(r'\node[blk=clk] (c2) at (33.4,17.6) {U8 555 (pot RV311) $\rightarrow$\\ U22 $\div$16 $\rightarrow$ CLK\_A};')
    o.append(r'\node[blk=clk] (rst) at (22.9,17.6) {U9 74HC14: power-on reset\\ + AVG RESET button};')
    o.append(r'\node[anchor=south west, font=\bfseries\fontsize{7.5}{9}\selectfont] at (21.1,18.45) {Clocks, reset and switches (sheet 3): CLK\_S drives Feature 3, CLK\_A drives Feature 4};')
    o.append(r'\node[blk=sw] at (37.4,17.6) {SW301 / SW311 open:\\ fast demo $\times$100\\SW331 hold on/off};')
    o.append(r'''\node[anchor=north west, font=\fontsize{6.6}{8}\selectfont, text width=20cm, align=left] at (0.6,21.0) {%
Colours: \textcolor{ana!70!black}{\textbf{analog}} \quad \textcolor{f3!70!black}{\textbf{Feature 3}} \quad \textcolor{f4!70!black}{\textbf{Feature 4}} \quad \textcolor{clk!70!black}{\textbf{clocks / reset}}. \ Sn = sheet number.\\
Display 1 shows the level only after it has been stable for the hold time; its decimal point (DP) is lit while waiting.\\
Display 2 shows the rounded average of the last 256 samples (16 blocks $\times$ 16 samples), updated every $T_{avg}/16$.};''')

    # BOM
    tab, ics = bom()
    o.append(r'\node[anchor=west, font=\bfseries\fontsize{9}{10}\selectfont] at (0.6,15.3) {Bill of materials};')
    o.append(rf'\node[anchor=north west, font=\fontsize{{6.4}}{{7.7}}\selectfont, inner sep=0pt] at (0.6,14.9) {{{tab}}};')

    # power & decoupling drawing
    o.append(r'''
\node[font=\bfseries\fontsize{9}{10}\selectfont, anchor=west] at (16.6,15.3) {Power and decoupling};
\begin{scope}[shift={(17.0,10.6)}, font=\fontsize{6.5}{7.5}\selectfont]
\draw (0,3.4) node[left]{+5V in} to[short,o-*] (1.2,3.4) -- (9.6,3.4) node[right]{\textcolor{vcc}{+5V rail}};
\draw (0,0) node[left]{0V} to[short,o-*] (1.2,0) -- (9.6,0) node[right]{\textcolor{gndc}{GND rail}};
\draw (1.2,3.4) to[eC, l_={C190 100$\mu$F}] (1.2,0);
\draw (3.4,3.4) to[C, l={100 nF}] (3.4,0);
\draw (5.2,3.4) to[C, l={100 nF}] (5.2,0);
\node at (6.5,1.7) {$\cdots$};
\draw (7.8,3.4) to[C, l={100 nF}] (7.8,0);
\node[align=left, anchor=north west, text width=8.6cm] at (0,-0.35) {Supply: regulated 5.0 V, at least 1 A (LS logic + 14 segments $\approx$ 0.5 A). One 100 nF ceramic from VCC to GND at \emph{every} IC, legs $<$ 1 cm. One 100 $\mu$F (C190, C191) where power enters each breadboard. Analog (sheet 2) and logic share GND at one point near the supply.};
\end{scope}''')
    # conventions + changes
    o.append(textbox(28.4, 15.6, 11.4, r'''
\textbullet\ \textbf{Net labels}: two pins with the same label are wired together. \textcolor{vcc}{+5V}, \textcolor{gndc}{GND}, \textcolor{black!40}{n.c.} = leave open.\\
\textbullet\ $\dagger$ = this net goes from a 74LS output into a CMOS (74HC / CD40xx) input. Add a 4.7 k$\Omega$ pull-up to +5V on it (LS high level is only $\approx$3.4 V; CMOS needs 3.5 V).\\
\textbullet\ Unused gate inputs are tied to GND (shown). Never leave a CMOS input floating.\\
\textbullet\ \textbf{(via R)} = through the series resistor shown on that sheet.\\
\textbullet\ Active-low pins carry an overbar. Pin 1 is the dot on each box.\\
\textbullet\ Ref numbers are new (U1--U57). They do not match the old Proteus files.''', 'Conventions'))
    o.append(textbox(28.4, 9.4, 11.4, r'''
1. \textbf{Hold timer}: 1$\times$74LS161 (16 counts) with 20k/100k/4.7$\mu$F gives only 1--11.5 s. Now 3$\times$74LS161 (4096 counts) and a 1 $\mu$F film capacitor: 28.7--312 s.\\
2. \textbf{Averaging clock}: 555 runs at $T_{avg}/4096$ and U22 divides by 16. A 1 $\mu$F film capacitor replaces the large electrolytic (leakage made the timing unreliable): 295--1430 s.\\
3. \textbf{Rounding in block stage}: block sums are preloaded with +8 (U27). Without it the average reads $\approx$0.5 level low.\\
4. \textbf{DP} is driven by $\overline{\mbox{EN}}$ (waiting), not by the XOR output (that is only one clock long).\\
5. LM358 second half used as a buffer, so the RC pre-filter does not load the Sallen-Key.\\
6. U2 555 pulse shaper and CD4082 are no longer needed.''', 'Changes from the brief (Rev A $\rightarrow$ Rev B)', fill='yellow!8'))
    o.append(END)
    return '\n'.join(o)


# ================================================================ SHEET 2 (analog)
def sheet2():
    o = [frame(2, 'Stage 1 and 2: LDR, 3rd-order anti-alias filter, logarithmic flash ADC with hysteresis',
               'Analog part. All values are for a single +5 V supply. LM358 and LM339 inputs work from 0 V up to 3.5 V.')]
    o.append(r'''
\begin{scope}[font=\fontsize{7}{8}\selectfont]
% ---------------- front end
\draw (2,25.2) node[vcc]{+5V} to[phR, l_={LDR1 GL5528}] (2,21.5) coordinate(vldr) to[R, l_={R201 1k}] (2,18.6) node[ground]{};
\draw (vldr) to[short,*-] (2.6,21.5) to[R, l={R202 10k}] (4.6,21.5) coordinate(vrc);
\draw (vrc) to[C, *-, l_={C201 1$\mu$F}] (4.6,18.6) node[ground]{};
\node[op amp, anchor=+, scale=0.85] (u1b) at (6.0,21.5) {};
\draw (vrc) -- (u1b.+);
\draw (u1b.-) -- ++(-0.3,0) -- ++(0,1.0) coordinate(fb1) -| ($(u1b.out)+(0.3,0)$) -- (u1b.out);
\node[font=\fontsize{6.5}{7}\selectfont, align=center] at ($(u1b.center)+(0,-1.15)$) {U1B buffer\\pins 5(+) 6($-$) 7};
\draw (u1b.out) to[short,-*] ($(u1b.out)+(0.3,0)$) coordinate(vbuf) to[R, l={R203 10k}] ++(2.6,0) coordinate(nx) to[R, -*, l={R204 10k}] ++(2.8,0) coordinate(ny);
\draw (ny) to[C, l={C203 10$\mu$F}] ($(ny)+(0,-2.9)$) node[ground]{};
\node[op amp, anchor=+, scale=0.85] (u1a) at ($(ny)+(0.6,0)$) {};
\draw (ny) -- (u1a.+);
\draw (nx) to[C, *-, l_={C202 10$\mu$F NP}] ($(nx)+(0,2.4)$) -| ($(u1a.out)+(0.45,0)$) coordinate(vf);
\draw (u1a.-) -- ++(-0.3,0) -- ++(0,1.0) -| ($(u1a.out)+(0.45,0)$);
\draw (u1a.out) -- (vf) to[short,*-o] ++(1.6,0) node[right]{\textbf{V\_FILT} $\rightarrow$ comparators};
\node[font=\fontsize{6.5}{7}\selectfont, align=center] at ($(u1a.center)+(0,-1.15)$) {U1A Sallen-Key\\pins 3(+) 2($-$) 1};
\node[font=\fontsize{6}{7}\selectfont, text=net] at ($(vldr)+(0.75,-0.3)$) {V\_LDR};
\node[font=\fontsize{6}{7}\selectfont, text=net] at ($(vrc)+(0.5,-0.3)$) {V\_RC};
\node[font=\fontsize{6}{7}\selectfont, text=net] at ($(vbuf)+(0.15,-0.3)$) {V\_BUF};
\node[font=\fontsize{6}{7}\selectfont, text=net] at ($(nx)+(-0.45,-0.3)$) {N\_X};
\node[font=\fontsize{6}{7}\selectfont, text=net] at ($(ny)+(0.2,-0.4)$) {N\_Y};
\end{scope}''')
    # comparators
    cmp = []
    R_ladder = ['560', '220', '330', '560', '820', '1.5k', '2.2k', '3.9k']  # bottom -> top
    vth = ['0.28', '0.39', '0.55', '0.83', '1.23', '1.98', '3.07']
    pins = {1: ('U2', '2', '5', '4'), 2: ('U2', '1', '7', '6'), 3: ('U2', '14', '9', '8'), 4: ('U2', '13', '11', '10'),
            5: ('U3', '2', '5', '4'), 6: ('U3', '1', '7', '6'), 7: ('U3', '14', '9', '8')}
    cmp.append(r'\begin{scope}[font=\fontsize{6.6}{7.6}\selectfont]')
    cmp.append(r'\coordinate (L) at (22.4,0); \coordinate (BUS) at (24.4,0);')
    for k in range(1, 8):
        y = 3.6 + (k - 1) * 3.2
        u, po, pp, pm = pins[k]
        cmp.append(rf'\node[op amp, scale=0.8] (c{k}) at (29.0,{y + 0.4}) {{}};')
        cmp.append(rf'\node[font=\fontsize{{6}}{{7}}\selectfont, align=center] at (c{k}.center) {{\,\,{u}}};')
        cmp.append(rf'\draw (c{k}.-) -- (c{k}.- -| L) coordinate (t{k});')
        cmp.append(rf'\node[font=\fontsize{{6}}{{7}}\selectfont, anchor=south west, text=net] at ($(t{k})+(0.05,0)$) {{VTH{k} = {vth[k - 1]} V}};')
        cmp.append(rf'\node[font=\fontsize{{5}}{{6}}\selectfont, anchor=south east, text=black!60] at ($(c{k}.-)+(0,0)$) {{{pm}}};')
        cmp.append(rf'\node[font=\fontsize{{5}}{{6}}\selectfont, anchor=north east, text=black!60] at ($(c{k}.+)+(0,0)$) {{{pp}}};')
        cmp.append(rf'\draw (c{k}.+ -| BUS) to[R, l={{R22{k} 10k}}, *-*] ($(c{k}.+)+(-0.55,0)$) coordinate (ip{k}) -- (c{k}.+);')
        cmp.append(rf'\draw (ip{k}) -- ++(0,-0.95) to[R, l_={{R23{k} 1M}}] ($(c{k}.out |- ip{k})+(0.35,-0.95)$) -- ($(c{k}.out)+(0.35,0)$);')
        cmp.append(rf'\draw (c{k}.out) to[short, -*] ($(c{k}.out)+(0.35,0)$) to[short,-*] ($(c{k}.out)+(1.25,0)$) coordinate (o{k}) to[short,-o] ($(c{k}.out)+(2.6,0)$) node[right, font=\fontsize{{8}}{{9}}\selectfont\bfseries, text=net] {{C{k}}};')
        cmp.append(rf'\draw (o{k}) to[R, l_={{R24{k} 3.3k}}] ++(0,1.25) node[vcc, scale=0.8]{{+5V}};')
        cmp.append(rf'\node[font=\fontsize{{5}}{{6}}\selectfont, anchor=south, text=black!60] at ($(c{k}.out)+(0.12,0)$) {{{po}}};')
        cmp.append(rf'\node[font=\fontsize{{5.5}}{{6}}\selectfont, text=net, anchor=north] at ($(ip{k})+(0.0,-0.05)$) {{IP{k}}};')
    # ladder
    cmp.append(r'\draw (22.4,26.3) node[vcc]{+5V} to[R, l_={R218 3.9k}] (t7);')
    for k in range(7, 1, -1):
        cmp.append(rf'\draw (t{k}) to[R, *-, l_={{R21{k} {R_ladder[k - 1]}}}] (t{k - 1});')
    cmp.append(r'\draw (t1) to[R, *-, l_={R211 560}] (22.4,1.9) node[ground]{};')
    cmp.append(r'\draw (24.4,26.0) node[above]{\textbf{V\_FILT}} -- (c1.+ -| BUS);')
    cmp.append(r'\end{scope}')
    o += cmp
    # unused comparator + IC boxes
    for i, r in enumerate(['U1', 'U2', 'U3']):
        o.append(ic_grid([r], 0.2 + 6.6 * i, 16.0, 0.4, colw=6.6))
    o.append(textbox(0.7, 10.9, 19.3, r'''
\textbf{LDR divider}: R201 = 1 k$\Omega$ puts levels 1--7 at about 8--930 lux (typical GL5528; trim R201 for your LDR). With 10 k the display saturates at $\approx$35 lux.\\
\textbf{RC pre-filter}: $f_1 = \frac{1}{2\pi\,10\mathrm{k}\cdot 1\mu\mathrm{F}} = 15.9$ Hz (source resistance R201$\parallel$LDR $\leq$ 1 k$\Omega$ only lowers $f_1$ slightly).\\
\textbf{Sallen-Key (unity gain, equal parts)}: $f_c = \frac{1}{2\pi RC} = \frac{1}{2\pi\,10\mathrm{k}\cdot 10\mu\mathrm{F}} = 1.59$ Hz, $Q = 0.5$.\\
$H(s) = \dfrac{1}{1+s/\omega_1}\cdot\dfrac{\omega_c^2}{s^2 + 2\omega_c s + \omega_c^2}$. \ At 50 Hz: SK $-59.9$ dB, total $-70.3$ dB. \ At 100 Hz: total $-88$ dB.\\
U1B buffers the RC stage, so the two stages do not load each other and the numbers above are exact.\\[2pt]
\textbf{Ladder}: $I = 5\,\mathrm{V}/10.09\,\mathrm{k}\Omega = 0.496$ mA. Step ratio $\approx$1.4--1.6 (log spacing). Use 1\,\% resistors.\\
\textbf{Hysteresis}: ideal $\Delta V = 5\,\mathrm{V}\cdot\frac{10\mathrm{k}}{1\mathrm{M}+10\mathrm{k}} = 49.5$ mV. With $V_{OL}\approx0.15$ V and the 3.3k pull-up: $\Delta V \approx 10\mathrm{k}\left(\frac{5\,\mathrm{V}}{1\mathrm{M}+3.3\mathrm{k}}-\frac{V_{OL}}{1\mathrm{M}}\right) \approx 48.4$ mV (LTspice 48.9 mV). Turn-on at $\approx1.01\,V_{TH}$, turn-off $\approx$49 mV lower.\\
\textbf{Unused comparator} (U3 pins 10, 11, 13): IN+ to GND, IN$-$ to VTH7, output open. Its output is then defined LOW.\\
C202 sees both polarities: use X7R ceramic or a bipolar electrolytic. Comparator outputs C1--C7 go to sheet 3.''', 'Design equations'))
    o.append(END)
    return '\n'.join(o)


# ================================================================ SHEET 3
def sheet3():
    o = [frame(3, 'Encoder, clocks with fast-demo switches, power-on / AVG reset, stability on/off switch',
               'The 555 timers set how long to wait; flip-flop counters on sheets 4 and 5 divide them down. Small film capacitors keep the timing accurate.')]
    net = lambda c, name, side='right': rf'\node[{side}, font=\fontsize{{7}}{{8}}\selectfont\bfseries, text=net] at ({c}) {{{name}}};'

    def clock(x, y, tag, ra, rb, rv, cn, cf, cv, refs, title, rng):
        rR, rB, rV, cN, cF, cV, sw = refs
        return rf'''
\begin{{scope}}[shift={{({x},{y})}}, font=\fontsize{{6.6}}{{7.6}}\selectfont]
\node[anchor=west, font=\bfseries\fontsize{{8}}{{9}}\selectfont] at (-0.4,1.0) {{{title}}};
\draw (0,0.4) node[vcc]{{+5V}} to[R, l_={{{rR} {ra}}}] (0,-1.3) coordinate(dis) to[R, *-, l_={{{rB} {rb}}}] (0,-3.0) to[pR, n=pot, l_={{{rV} {rv}}}] (0,-4.9) coordinate(th);
\draw (pot.wiper) -- ++(0.35,0) |- (0,-3.6);
\draw (dis) -- ++(1.0,0) node[right, font=\fontsize{{7}}{{8}}\selectfont\bfseries, text=net]{{DIS\_{tag}}};
\draw (th) to[short,*-*] (1.4,-4.9) -- (3.6,-4.9);
\draw (1.4,-4.9) to[C, l_={{{cF} {cf}}}] (1.4,-7.0) node[ground]{{}};
\draw (3.6,-4.9) to[nos, l_={{{sw}}}] (3.6,-6.2) to[C, l_={{{cN} {cn}}}] (3.6,-7.6) node[ground]{{}};
\node[anchor=west, font=\fontsize{{6}}{{7}}\selectfont, align=left] at (4.5,-5.55) {{closed = normal\\open = fast demo ($\times$100)}};
\draw (th) -- (-1.0,-4.9) node[left, font=\fontsize{{7}}{{8}}\selectfont\bfseries, text=net]{{TH\_{tag}}};
\draw (4.4,-1.3) node[left, font=\fontsize{{7}}{{8}}\selectfont\bfseries, text=net]{{CV\_{tag}}} -- (5.2,-1.3) to[C, l_={{{cV} {cv}}}] (5.2,-2.9) node[ground]{{}};
\node[anchor=north west, text width=8.6cm, align=left, font=\fontsize{{6.6}}{{8}}\selectfont] at (-1.5,-8.1) {{{rng}}};
\end{{scope}}'''
    o.append(clock(2.4, 25.0, 'S', '4.7k', '2.7k', '50k', '1$\\mu$F film', '10nF', '10nF',
                   ('R301', 'R302', 'RV301', 'C301', 'C302', 'C303', 'SW301'), 'U7 stability clock (to CLK\\_S)',
                   r'$T = 0.693(R_A + 2R_B)C$ = 7.0--76.3 ms. Hold = 4096 $T$ = \textbf{28.7--312 s}. Fast demo (10 nF): 0.29--3.1 s.'))
    o.append(clock(2.4, 14.2, 'A', '10k', '47k', '200k', '1$\\mu$F film', '10nF', '10nF',
                   ('R311', 'R312', 'RV311', 'C311', 'C312', 'C313', 'SW311'), 'U8 averaging clock (to CLK\\_555A)',
                   r'$T$ = 72--349 ms. U22 divides by 16, U23 by 16, the window holds 16 blocks: $T_{avg} = 4096\,T$ = \textbf{295--1430 s} (mark 300 s and 900 s on the dial). Fast demo: 3--14 s.'))
    # reset networks
    o.append(r'''
\begin{scope}[shift={(14.6,25.0)}, font=\fontsize{6.6}{7.6}\selectfont]
\node[anchor=west, font=\bfseries\fontsize{8}{9}\selectfont] at (-0.4,1.0) {Power-on reset};
\draw (0,0.4) node[vcc]{+5V} to[R, l_={R321 10k}] (0,-2.2) coordinate(p) to[C, *-, l_={C321 10$\mu$F}] (0,-4.2) node[ground]{};
\draw (0,0.0) -- (1.2,0.0) to[D, l={D321}] (1.2,-2.2) -- (p);
\draw (p) -- (-1.0,-2.2) node[left, font=\fontsize{7}{8}\selectfont\bfseries, text=net]{POR\_S};
\node[anchor=west, font=\bfseries\fontsize{8}{9}\selectfont] at (4.0,1.0) {AVG RESET (Feature 4)};
\draw (5,0.4) node[vcc]{+5V} to[R, l_={R322 10k}] (5,-2.2) coordinate(q) to[C, *-, l_={C322 10$\mu$F}] (5,-4.2) node[ground]{};
\draw (5,0.0) -- (6.2,0.0) to[D, l={D322}] (6.2,-2.2) -- (q);
\draw (q) -- (4.0,-2.2) node[left, font=\fontsize{7}{8}\selectfont\bfseries, text=net]{POR\_A};
\draw (q) -- (7.4,-2.2) to[push button, l={SW321}] (7.4,-3.6) to[R, l={R323 100}] (7.4,-5.0) node[ground]{};
\node[anchor=north west, text width=9.5cm, align=left] at (-0.4,-5.3) {$\tau$ = 10k$\cdot$10$\mu$F = 0.1 s. The diodes empty the capacitors when power is switched off. U9 (74HC14 Schmitt) cleans the slow RC edge and splits the reset into four branches (RSTn\_A--D), each $\leq$ 5 LS clear inputs ($\leq$ 4 mA). Pressing SW321 clears only the averager.};
\end{scope}''')
    # bypass switch
    o.append(r'''
\begin{scope}[shift={(15.6,14.6)}, font=\fontsize{6.6}{7.6}\selectfont]
\node[anchor=west, font=\bfseries\fontsize{8}{9}\selectfont] at (-1.4,3.0) {Stability hold ON / OFF (SW331, Q1)};
\node[spdt, anchor=in, xscale=-1] (sw) at (0,0) {};
\node[font=\fontsize{6}{7}\selectfont] at ($(sw.center)+(0,0.55)$) {SW331};
\draw (sw.out 1) -- ++(-0.4,0) node[left, font=\fontsize{6}{7}\selectfont]{\textcolor{vcc}{+5V}: OFF (bypass)};
\draw (sw.out 2) -- ++(-0.4,0) node[left, font=\fontsize{6}{7}\selectfont]{\textcolor{gndc}{GND}: ON (hold)};
\draw (sw.in) to[R, l={R331 1k}] ++(2.0,0) coordinate(bb);
\node[npn, anchor=B] (q1) at (bb) {}; \node[anchor=west] at ($(q1.center)+(0.25,0)$) {Q1 BC547};
\draw (q1.E) node[ground]{};
\draw (q1.C) -- ++(0,0.4) coordinate(cc) to[R, l_={R332 1k}] ++(0,1.4) node[vcc, scale=0.8]{};
\draw (cc) to[short,*-] ++(1.2,0) node[right, font=\fontsize{7}{8}\selectfont\bfseries, text=net]{BYP\_n};
\node[anchor=north west, text width=8.6cm, align=left] at (-1.4,-1.4) {BYP\_n = 0 when SW331 is OFF. U4 (sheet 3) inverts it to BYPASS, which forces EN = 1, so Display 1 follows every sample.};
\end{scope}''')
    o.append(ic_grid(['U7', 'U8', 'U9'], 26.4, 26.4, 3.0, colw=6.6))
    o.append(ic_grid(['U4', 'U5', 'U6'], 33.3, 26.4, 3.0, colw=6.8))
    o.append(textbox(13.6, 10.0, 12.2, r'''
Thermometer code from the comparators: $C_k = 1$ when $V_{FILT} > V_{TH,k}$. \ $X_2X_1X_0$ = number of 1s.\\[1pt]
$X_2 = C_4$ \qquad (no gate: the C4 wire \emph{is} X2)\\
$X_1 = C_6 + C_2\overline{C_4}$\\
$X_0 = C_7 + C_5\overline{C_6} + C_3\overline{C_4} + C_1\overline{C_2}$\\[1pt]
Gates: U4 (3 NOT), U5 (4 AND: T1..T4), U6 (4 OR: X1, O1, O2, X0). Checked for all 8 levels.\\[1pt]
Spare U4 gates: gate 4 makes WAIT = $\overline{\mbox{EN}}$ for the DP LED; gate 5 makes BYPASS = $\overline{\mbox{BYP\_n}}$.\\
X2..X0 go to the sample register (sheet 4) and the block adder (sheet 5).''', 'Encoder (gates only)'))
    o.append(END)
    return '\n'.join(o)


# ================================================================ SHEET 4
def sheet4():
    o = [frame(4, 'Feature 3: stability hold (30--300 s, pot adjustable, on/off switch, DP waiting indicator)',
               'A new level reaches Display 1 only after the sampled level has stayed the same for 4096 clock ticks in a row.')]
    o.append(ic_grid(['U10', 'U11', 'U12', 'U13', 'U14', 'U15', 'U16', 'U17', 'U18', 'U19', 'U20', 'U21'], 0.3, 26.3, 3.0, colw=6.4))
    o.append(textbox(26.2, 13.0, 13.6, r'''
\textbf{1. Sample}: on each CLK\_S rising edge, U10/U11 store X $\rightarrow$ XS, and U11/U12 store the old XS $\rightarrow$ XP.\\
\textbf{2. Compare}: U13 XORs XS with XP. Any difference makes DIFF = 1 (U14 gate J).\\
\textbf{3. Count}: CLRQ = DIFF + RST\_S (U14 gate K) $\rightarrow$ U15 $\rightarrow$ CNT\_CLRn clears U16--U18. Otherwise the 12-bit counter counts CLK\_S ticks. U16 RCO enables U17, U17 RCO enables U18.\\
\textbf{4. Done}: after 4095 equal ticks U18 RCO = DONE = 1. DONE\_n stops the counter (ENP = 0), so DONE stays 1.\\
\textbf{5. Load}: EN = DONE + BYPASS (U14 gate L). CLK\_DISP = $\overline{\mbox{CLK\_S}}\cdot$EN (U19) loads XS into U20/U21 on the \emph{falling} edge of CLK\_S, half a period after XS changed, so the data is settled. No race.\\
\textbf{6. DP}: WAIT = $\overline{\mbox{EN}}$ (U4 gate 4) lights the DP of Display 1 through R620 470 $\Omega$ while a new level is being checked.\\[2pt]
Hold time $= 4096 \times T_{CLK\_S}$ = 28.7--312 s with RV301. A level that changes back within the hold time never reaches the display.\\[2pt]
Simulated at gate level: steady level, 300-tick transient (rejected, DP on), real change (accepted after 4097 ticks), bypass (follows in 1 tick).''', 'How it works'))
    o.append(textbox(26.2, 26.3, 13.6, r'''
4.7 k$\Omega$ to +5V on: DF2, DF1, DF0, DONE (R401--R404: LS $\rightarrow$ CD4075) and D1A, D1B, D1C (R405--R407: LS $\rightarrow$ 74HC decoder).\\[2pt]
CD4075 is CMOS 4000-series: its outputs drive at most one LS input each (CLRQ $\rightarrow$ U15 only; EN $\rightarrow$ U19 + U4). Do not add more LS loads to them.\\[2pt]
CLK\_S comes straight from U7 pin 3 (a 555 can drive all 10 clock inputs).\\[2pt]
RSTn\_A clears U10, U11; RSTn\_B clears U12, U20, U21 (power-on only).''', 'Pull-ups and loading', fill='yellow!8'))
    o.append(END)
    return '\n'.join(o)


# ================================================================ SHEET 5
def sheet5():
    o = [frame(5, 'Feature 4: 256-sample two-stage cascaded CIC moving average (300--900 s, pot adjustable, AVG RESET)',
               r'Stage 4A sums 16 samples (block decimator). Stage 4B keeps a sliding sum of the last 16 block values: $S_{new} = S_{old} + X_{new} - X_{old}$.')]
    o.append(ic_grid(['U22', 'U23', 'U24', 'U25', 'U26', 'U27', 'U28', 'U29', 'U30', 'U31', 'U32', 'U33', 'U34', 'U35', 'U36',
                      'U37', 'U38', 'U39', 'U40', 'U41', 'U42', 'U43'], 0.3, 26.3, 3.0, colw=6.2))
    o.append(textbox(31.4, 26.3, 8.5, r'''
\textbf{Clocks}: U22 divides CLK\_555A by 16 $\rightarrow$ CLK\_A (QD, square wave). U23 counts 16 CLK\_A edges; BLK\_END = RCO = 1 during count 15.\\
\textbf{4A block sum}: U28/U29 add X to the accumulator F (U30) on each CLK\_A rise.\\
\textbf{Dump}: while BLK\_END = 1, U25/U26 force G = 0 and U27 forces bit 3 = 1, so the next block starts at +8 (rounding: $\lfloor(\Sigma+8)/16\rfloor$).\\
\textbf{DCLK} = BLK\_END$\cdot\overline{\mbox{CLK\_A}}$ (U25 gate 1): one pulse per block at the CLK\_A falling edge, when P = full 16-sample sum. P6..P4 = block average $X_{new}$.\\
\textbf{4B}: U31--U36 (3 bits $\times$ 16 stages) delay $X_{new}$ by 16 blocks $\rightarrow$ XO = $X_{old}$ (QH$'$ is the shift-register output; $\overline{\mbox{OE}}$ = 1, RCLK unused).\\
U37: DD = $X_{new} + \overline{X_{old}} + 1 = X_{new}-X_{old}$ (4-bit two's complement, B4 = 1 is the sign extension of $\overline{X_{old}}$).\\
U38/U39: N = S + DD, DD3 copied to the upper bits (sign extension). U40--U43 hold S on DCLK.\\
\textbf{Rounding}: AVG RESET clears S to 8 (U41 bit 3 uses $\overline{\mbox{PRE}}$), so Display 2 = S6..S4 = $\lfloor(\Sigma+8)/16\rfloor$ = round($\Sigma$/16).\\[2pt]
$H(z) = \dfrac{1}{256}\cdot\dfrac{1-z^{-16}}{1-z^{-1}}\cdot\dfrac{1-z^{-256}}{1-z^{-16}} = \dfrac{1-z^{-256}}{256(1-z^{-1})}$\\[2pt]
After AVG RESET, Display 2 rises to the true value over one full window (16 blocks), as the delay line fills.''', 'How it works'))
    o.append(textbox(31.4, 9.2, 8.5, r'''
$\dagger$ 4.7 k$\Omega$ pull-ups R501--R507 on P4, P5, P6, DCLK (LS $\rightarrow$ 74HC595) and S4, S5, S6 (LS $\rightarrow$ 74HC decoder).\\
RSTn\_C: U30, U40, U41. RSTn\_D: U22, U23, U42, U43, U31--U36.\\
Gate-level simulation: 40 blocks of noisy data (level 2 then 6) matched the reference model at every block. Reset gives S = 8.''', 'Notes', fill='yellow!8'))
    o.append(END)
    return '\n'.join(o)


# ================================================================ SHEET 6
def sheet6():
    o = [frame(6, 'Gate-level octal (0--7) to 7-segment decoders and the two common-cathode displays',
               'No 7-segment decoder IC. Each display has 7 gate chips. Inputs A = MSB, C = LSB. Each segment goes through 330 $\\Omega$ to the display pin.')]
    o.append(ic_grid(['U44', 'U45', 'U46', 'U47', 'U48', 'U49', 'U50', 'DS1'], 0.3, 26.3, 3.0, colw=6.4))
    o.append(ic_grid(['U51', 'U52', 'U53', 'U54', 'U55', 'U56', 'U57', 'DS2'], 13.1, 26.3, 3.0, colw=6.4))
    o.append(textbox(26.2, 26.3, 13.6, r'''
Display 1: A,B,C = D1A, D1B, D1C (sheet 4). \ Display 2: A,B,C = S6, S5, S4 (sheet 5).\\[3pt]
\renewcommand{\arraystretch}{1.05}
\begin{tabular}{@{}c|ccccccc@{}}
ABC & a & b & c & d & e & f & g\\\hline
0 000 & 1&1&1&1&1&1&0\\ 1 001 & 0&1&1&0&0&0&0\\ 2 010 & 1&1&0&1&1&0&1\\ 3 011 & 1&1&1&1&0&0&1\\
4 100 & 0&1&1&0&0&1&1\\ 5 101 & 1&0&1&1&0&1&1\\ 6 110 & 1&0&1&1&1&1&1\\ 7 111 & 1&1&1&0&0&0&0\\
\end{tabular}\\[4pt]
With $P = \overline{B}\,(A\oplus C)$ (true only for 1 and 4):\\
$a = \overline{P}$\\
$b = \overline{A} + \overline{B\oplus C}$\\
$c = A + \overline{B} + C$\\
$d = \overline{P + ABC}$\\
$e = \overline{C}\,(\overline{A} + B)$\\
$f = \overline{B}\,\overline{C} + A\,\overline{BC}$\\
$g = (A\oplus B) + B\,\overline{C}$\\[2pt]
All 8 digits checked on both decoders in the gate-level simulation.''', 'Truth table and equations'))
    o.append(textbox(26.2, 8.2, 13.6, r'''
R601--R607 (Display 1) and R611--R617 (Display 2): 330 $\Omega$ from each segment net (D1\_a..D1\_g, D2\_a..D2\_g) to the display pin. 74HC outputs give $\approx$7 mA per segment.\\
R620 470 $\Omega$: WAIT $\rightarrow$ DS1 pin 5 (DP). DS2 DP not used.\\
5161AS pins 3 and 8 (common cathode) to GND. Optional: 74LS48 instead of each 7-chip decoder (ask the lecturer first).''', 'Display wiring', fill='yellow!8'))
    o.append(END)
    return '\n'.join(o)


PRE = r'''\documentclass[10pt]{article}
% ALII master schematic, Rev B. Generated from a netlist that was checked by gate-level simulation.
% Compile: pdflatex ALII_Master_Schematic.tex   (needs circuitikz, tikz, booktabs, xcolor)
\usepackage[a3paper,landscape,margin=7mm]{geometry}
\usepackage[american, siunitx]{circuitikz}
\usepackage{booktabs,array,amsmath}
\usetikzlibrary{calc,positioning,arrows.meta}
\pagestyle{empty}
\setlength{\parindent}{0pt}
\definecolor{net}{RGB}{0,70,140}
\definecolor{vcc}{RGB}{190,20,20}
\definecolor{gndc}{RGB}{20,90,30}
\definecolor{ana}{RGB}{40,120,200}
\definecolor{dig}{RGB}{120,120,120}
\definecolor{f3}{RGB}{220,120,0}
\definecolor{f4}{RGB}{140,60,190}
\definecolor{out}{RGB}{30,150,90}
\definecolor{clk}{RGB}{200,170,0}
\definecolor{sw}{RGB}{90,90,90}
\ctikzset{bipoles/length=1.05cm, tripoles/spdt/width=0.8, tripoles/spdt/height=0.6}
\tikzset{
  icbox/.style={draw, line width=0.7pt, fill=black!4},
  blk/.style={draw=#1!80!black, fill=#1!12, line width=0.7pt, rounded corners=2pt, align=center, minimum width=3.5cm, minimum height=1.25cm, font=\fontsize{7}{8.2}\selectfont},
  sig/.style={-{Latex[length=2mm]}, line width=0.7pt},
}
\begin{document}
'''

if __name__ == '__main__':
    body = sheet1() + sheet2() + sheet3() + sheet4() + sheet5() + sheet6()
    open(OUT, 'w', encoding='utf-8').write(PRE + body + '\\end{document}\n')
    print('wrote', OUT)
