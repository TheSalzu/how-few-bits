# How Few Bits Does a Qubit Need?

Measuring the minimum fixed-point bit width at which quantum behavior survives —
toward a sub-$50 FPGA handheld that teaches quantum mechanics through games.
Our MIT THINK Scholars 2026–27 project.

## The question

Cheap FPGA hardware does cheap math. We quantize a quantum emulator's amplitudes
after every gate and measure where the physics operationally dies:

| Test | Quantum behavior | Dead when |
|---|---|---|
| CHSH game | entanglement | win rate falls to ≤ 75% (classical ceiling) |
| Grover search (4 boxes) | quantum advantage | success falls to ≤ 50% (one-query classical best) |
| Output distributions | interference | TVD from float64 reference > 0.05 (shot noise ≈ 0.01–0.02 at 10k shots) |

Sweep: 16 → 4 fraction bits × stress depth, 10,000 seeded shots per cell.
Existing FPGA quantum emulators (FQsun, AMARETTO, AEQUAM) characterize numerical
fidelity at ≥16 bits; to our knowledge none identifies where quantum behavior
operationally fails, or targets the cost floor for educational hardware.

## The team

- **A'Legend Dickens** — Hardware & Cost: Verilog arithmetic core, cocotb
  verification against the Python reference, synthesis/cost sweep on Artix-7 +
  a low-cost part.
- **Matthew** — Experiment & Analysis: Python reference emulator, quantize(),
  the bit/depth sweep, statistics and figures.

Every Verilog module is tested by cocotb against the Python emulator — the
reference is the answer key for the silicon.

## Layout

    emulator/   Python reference emulator + games + sweep
    hardware/   Verilog (fxmul, cmac) + cocotb tests + synthesis results
    data/       sweep.csv — the experimental record
    proposal/   the THINK proposal

## Current progress

- [ ] TODO: penny-flip output (console wins 10000/10000 both strategies)
- [ ] TODO: first sweep figure

Research phase runs on free software only; THINK funding buys the handheld
build (spring 2027).
