# Zener Diode Avalanche Noise as an Entropy Source for Monte Carlo Option Pricing

An interdisciplinary hardware-to-finance feasibility study connecting **analogue avalanche-noise circuit design** with **Black–Scholes Monte Carlo European option pricing**. Created as a combination of personal research interest in physical random number generation and quantitative finance, alongside a course project for **Analog Electronic Technology** at **Tongji University**.

> **Important Scope Note:** The results currently included in this repository are generated exclusively from an **LTspice behavioural circuit simulation** and Python post-processing—not measurements from a physically constructed hardware prototype. Actual physical randomness and entropy quality remain to be established through PCB fabrication, real-time acquisition, and statistical validation.

![Black–Scholes Monte Carlo Simulation](spice/Figure_1.png)

---

## Project Overview & Pipeline

### 1. Analogue Avalanche-Noise Front-End (`spice/noise_generator.asc`)
The circuit models a reverse-biased Zener diode noise source followed by a two-stage $50\,\Omega$ wideband low-noise amplifier (LNA) chain:
- **Avalanche Noise Source:** A `1N759` $12\,\mathrm{V}$ Zener diode (`D1`) reverse-biased from a $+14\,\mathrm{V}$ rail (`V1`) through a $30\,\Omega$ current-limiting and sense resistor (`R1`), yielding a simulated bias current of $\approx 36.09\,\mathrm{mA}$.
- **Input AC Coupling:** `C1` ($470\,\mathrm{pF}$) blocks the $\sim 1.08\,\mathrm{V}$ DC pedestal across `R1` while coupling high-frequency noise into the amplifier chain ($f_{c1} \approx 5.3\,\mathrm{MHz}$).
- **Dual-Stage Wideband Amplification:** Two cascaded `MAX2650` LNA stages (`U1`, `U2`) powered from $+5\,\mathrm{V}$ (`V2`, decoupled by `C3 = 0.1 µF`) provide $18.3\,\mathrm{dB}$ per stage ($36.6\,\mathrm{dB}$ combined matched gain, internal $-3\,\mathrm{dB}$ pole at $\approx 899\,\mathrm{MHz}$).
- **Output Coupling & Termination:** `C2` ($470\,\mathrm{pF}$) removes residual DC offsets into a matched $50\,\Omega$ load (`RLOAD`, $f_{c2} \approx 3.4\,\mathrm{MHz}$), producing a simulated RMS noise voltage of $54.23\,\mathrm{mV}$ across `V(OUT)`.
- **Simulation Output:** Transient analysis (`.tran 0 401u 1u 2n`) exports `spice/noise_output.wav` as a 16-bit PCM waveform at $25\,\mathrm{MHz}$ ($10,001$ samples). Inside LTspice, `.subckt 1N759` synthesises avalanche noise deterministically using a sum of 12 shifted `white()` spline terms (`F_NOISE = 250Meg`, `V_AVAL = 8.4m`, `SEED = 0`).

### 2. Signal Conditioning: Simulation vs. Real Hardware
| Stage | Current Simulation Workflow | Proposed Physical Hardware Workflow |
| :--- | :--- | :--- |
| **Noise Source** | Behavioural LTspice `white()` sum (`SEED = 0`) | Real reverse-biased Zener avalanche breakdown |
| **Digitisation** | `.wave` export at $25\,\mathrm{MHz}$ ($16$-bit PCM) | Anti-aliased high-speed ADC capture |
| **Debiasing** | Not required / skipped | **Von Neumann debiasing** on raw bit pairs |
| **Distribution Mapping** | Inherently quasi-Gaussian from 12-term sum | **Box–Muller transformation** on uniform words |
| **Scaling** | Empirical **Z-score normalisation** ($Z_i = (x_i - \mu)/\sigma$) | Empirical Z-score verification after NIST testing |

### 3. Black–Scholes Monte Carlo Pricing (`black_scholes_pricing.py`)
The Python script loads `spice/noise_output.wav`, converts samples to `float64`, applies Z-score standardisation in `data_Checking()`, and prices a European call option under risk-neutral Geometric Brownian Motion:
- **Option Valuation:** Evaluates discounted terminal payoffs $C_0 = e^{-rT}\,\mathbb{E}[\max(S_T - K, 0)]$ across all **$N = 10,001$** standardised samples.
- **Path Simulation:** Discretises daily price steps over $\Delta t = 1/252\,\mathrm{yr}$ to plot `min(100, len(data) // int(252 * T))` complete paths. For a 1-year tenor ($T = 1$), $\lfloor 10,001 / 252 \rfloor = \mathbf{39}$ simulated asset trajectories are plotted in `spice/Figure_1.png`.

---

## Repository Structure

```text
analog_project/
├── README.md                  # Project overview and usage guide
├── black_scholes_pricing.py   # WAV standardisation, European call pricer & path plotter
├── paper.tex                  # Complete 5-page LaTeX research paper
└── spice/
    ├── noise_generator.asc    # LTspice circuit schematic & behavioural models
    ├── MAX2650.asy            # Custom LTspice symbol for the MAX2650 LNA
    ├── noise_output.wav       # 16-bit, 25 MHz simulated output waveform (10,001 samples)
    └── Figure_1.png           # Simulated 39-path Black–Scholes trajectory output
```

> **Git Tip:** When pushing to GitHub, ignore bulky LTspice transient files (`spice/*.raw`, `spice/*.op.raw`, `spice/*.db`, `spice/*.log`) in `.gitignore`—in particular, `noise_generator.raw` exceeds $100\,\mathrm{MB}$.

---

## Getting Started

1. **Circuit Simulation (Optional):** Open `spice/noise_generator.asc` in LTspice and run the transient simulation to regenerate `spice/noise_output.wav`.
2. **Option Pricing & Path Generation:**
   ```bash
   pip install numpy scipy matplotlib
   python black_scholes_pricing.py
   ```
   *(Note: `main()` in `black_scholes_pricing.py` currently uses an absolute Windows path for `infile`; update it to `r"spice/noise_output.wav"` when running from another machine or OS, then enter $S_0$, $K$, $r$, $T$, and $\sigma$ at the prompts.)*
3. **Research Paper Compilation:** Compile `paper.tex` with `pdflatex paper.tex` (twice for cross-references) or upload `paper.tex` together with `spice/Figure_1.png` to Overleaf.

---

## Limitations & Future Hardware Validation

- **Deterministic Simulation:** LTspice's `white()` source with `SEED = 0` is deterministic; Z-score normalisation does not establish physical entropy, independence, or true Gaussianity.
- **Next Experimental Steps:**
  1. Fabricate an RF-shielded PCB (adding interstage DC-blocking capacitors between physical `MAX2650` chips and thermally safe biasing for the `1N759`).
  2. Sample the anti-aliased analogue output with a high-speed ADC.
  3. Implement **Von Neumann debiasing** and **Box–Muller transformation**, validate bit streams against **NIST SP 800-90B** entropy tests, and benchmark hardware-driven Monte Carlo prices against analytical Black–Scholes values and standard PRNGs.
