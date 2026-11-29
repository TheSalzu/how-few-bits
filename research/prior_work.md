# Prior work: FQsun + AMARETTO

## FQsun (Vu et al., arXiv 2411.04471)

- Five versions on a Xilinx ZCU102: FP16, FP32, and fixed-point FX16 / FX24 / FX32 (each fixed format = 1 sign + 1 integer bit + 14 / 22 / 30 fraction bits).
- Lowest precision tested is 16 bits. FX16 MSE is ~1e-7 to 5e-7, which the authors call inadequate for high-precision work; FP16 breaks on QFT because it can't represent amplitudes around 1/2^16.
- Fidelity is only reported for FP32, FX24 and FX32. There's no fidelity number at 16 bits, and nothing below 16.
- Their metrics are numerical (MSE, state fidelity). They never ask whether a behavior like entanglement or speedup survives.
- Resource trend we can reuse: DSP use falls with precision (FX32 = 56 DSP, FX24 = 28, FX16 = 14). Max power 2.41 W, benchmarked at 3–17 qubits.

## AMARETTO (Conti et al., arXiv 2411.09320, IEEE ICECS 2024)

- 20-bit fixed point: 2 integer + 18 fraction bits, round-to-nearest-even. One fixed precision with no sweep.
- 16 qubits on a low-cost AMD Kria KV260. RAM was the limit (100% BRAM); it uses only 11 of 1,248 DSPs at 100 MHz.
- Validation: about 50 OpenQASM circuits vs. Qiskit statevector, great-circle distance always < 0.05. That's a pass/fail threshold like our TVD > 0.05, but at a single bit width.
- No fidelity or error table, so it doesn't measure how low precision can go.
- ⚠️ Its comparison table cites an earlier emulator (its ref [2]) using 10-bit fixed point at 2 qubits. That's below 16 bits, so our README line "existing emulators characterize at ≥16 bits" needs a fix. Find and read ref [2] before we claim anything about low precision.

## What this means for us

Neither paper sweeps bit width down to where quantum behavior fails operationally (CHSH, Grover, TVD). Our "to our knowledge" claim holds only if AMARETTO's ref [2] doesn't do that either.
