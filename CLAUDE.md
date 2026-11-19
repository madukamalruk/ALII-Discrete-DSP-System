# ALII — Ambient Light Intensity Indicator (Rev B)

Discrete-logic DSP light meter for the EE DSP hardware project. **No MCU, no programmable logic, no ADC/DAC/decoder IC.**
LDR → buffered RC + Sallen-Key LPF (3rd order) → 7-comparator log flash ADC → gate encoder →
Feature 3 (stability hold, 30–300 s, Display 1 + DP) and Feature 4 (exact 256-sample cascaded-CIC moving average, 300–900 s, Display 2).
57 ICs + 2× 5161AS displays, single 5 V supply.

Docs: `docs/prd.md` (as-built spec), `docs/plan.md` (done / next), `docs/decisions.md` (why). User-facing overview: `README.md`.

**Deadline: 2026-11-27** (submission / demo / viva).

## Source of truth
- `netlist/alii_netlist.py` is the single source of truth for the digital design (57 ICs, pins, nets).
- `ALII_Master_Schematic.tex` and the tables in `Breadboard_Wiring_and_Viva_Guide.md` are **generated** from it.
  Never hand-edit them: change the netlist, then regenerate.
- `generate_dsp_plots.py` holds the analog/DSP Python models and writes `figures/fig1..fig4`.

## Commands (run from this folder)
```powershell
python netlist/alii_sim.py            # gate-level sim + ERC; must print "RESULT: ALL PASS"
python netlist/gen_schematic.py       # rewrites ALII_Master_Schematic.tex
python netlist/gen_wiring_guide.py    # rewrites wiring guide tables
python generate_dsp_plots.py          # rewrites figures/
python netlist/gen_vectors.py         # Proteus stimulus + expected displays -> rev_b_simulations/vectors/
python netlist/compare_proteus.py --selftest              # must print SELFTEST: PASS
python netlist/compare_proteus.py <tango.net> --scope f3  # Proteus export vs netlist; must print RESULT: MATCH
python C:\Users\maduk\.gemini\config\skills\latex-report-generator\scripts\compile_latex.py ALII_Master_Schematic.tex
python C:\Users\maduk\.gemini\config\skills\latex-report-generator\scripts\compile_latex.py ALII_Final_Report.tex
```
Needs Python 3 + numpy + matplotlib, and MiKTeX with circuitikz.
"Done" for any netlist change = `alii_sim.py` ALL PASS + schematic and guide regenerated + PDFs recompiled.

## Design rules / constraints
- Brief: programmable ICs and ICs that perform a complete task are **banned**; gates, flip-flops, op-amps, comparators, 555s are allowed.
- **Lecturer approvals (Dr. Logee):** `74HC595` shift register and `74LS83` adder are **explicitly approved**.
  `74LS48` / `CD4511` decoders are **not** part of the design — only an optional breadboard space-saver
  (saves ~12 chips) **if Dr. Logee approves it**. Default stays the gate-level decoders.
- 5 V single supply; LM358 output ceiling ≈ 3.5 V, so every ADC threshold must stay below it.
- Keep the 1 µF **film** timing capacitors and the fast-demo switch (÷100 time constants for the video).
- Display register loads on the **falling** clock edge (race-free) — do not change to rising.

## Verification status
- Rev B digital: `netlist/alii_sim.py` (zero-delay, gate-level) — ALL PASS.
- Rev A: Falstad 228/228 checks, Proteus models in `rev_a_simulations/`.
- Rev B analog filter, flash ADC and 555 clocks: LTspice verified (`simulations/ltspice/`).
- **Open:** Rev B digital not yet in Proteus (Step 3, tooling in `rev_b_simulations/`); breadboard not built. See `docs/plan.md`.

## Folders
- `netlist/` generator + sim scripts · `figures/` plots + oscilloscope captures · `rev_a_simulations/` older verified models.
- `../Archive_and_Reference_Files/` is **read-only reference** (Rev A work, a friend's repo, datasheets).
  Read it for history; never edit it, never copy it into this repo.
  Never open, extract or run `_Getintopc.com_*` files there (untrusted download).
- Keep `../ALII_Final_Deliverables_for_Narada.zip` untouched.

## Workflow
- Plan first for anything beyond a small fix; get OK before larger edits.
- Before claiming done: run `alii_sim.py` (and regenerate/recompile if the netlist changed) and show the output.
- Commit on a branch; never push without asking. Scan the staged diff for secrets first.
- Log non-obvious design choices in `docs/decisions.md`; tick items in `docs/plan.md`.
- User is fine with Sinhala/English (Singlish); keep technical terms in English.
