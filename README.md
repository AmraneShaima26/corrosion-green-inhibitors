# Ginger and turmeric extracts as corrosion inhibitors for A60 steel in 1.5 M HCl

A critical reanalysis, in Python, of the experimental data from a co-authored Master's thesis in process engineering (Batna 2 University, 2023).

## Key findings
- Highest tested gravimetric efficiency at 4 h: ginger 73.5 % (800 mg/L), turmeric 89.2 % (1000 mg/L). Single coupon per condition.
- The Langmuir model is not supported by the data.
- Blank corrosion rates from mass loss and Tafel analysis differ by a factor of about 200.
- The turmeric polarization signal is at the recording resolution, so its 99.6 % efficiency is not reliable.
- The raw files show a scan rate of 60 mV/min, not the 10 mV/min stated in the thesis.

![Polarization and open circuit potential curves](figures/electrochemistry_raw.png)

Repository author: Chaima Amrane.

## Authorship and contributions
- **Master's thesis (defended 4 July 2023):** Chaima Amrane and Laid Saouli.
- **Chaima Amrane:** all turmeric experiments and the related work.
- **Laid Saouli:** the ginger experiments.
- **Supervisor:** Dr. Hamada Abla (Batna 2 University).
- **Acknowledgement:** Dr. Oulmi Kafia (Batna 1 University) helped with the VoltaMaster data.
- **Code and reanalysis:** prepared with AI assistance (Claude).

## Methods
Gravimetry (mass loss), open circuit potential and potentiodynamic polarization. Extract concentrations from 200 to 1000 mg/L.

**Extracts.** Ginger and turmeric were obtained as dried pieces, washed, dried and coarsely ground. 20 g of ginger or turmeric powder in 500 mL of 1 M HCl, stirred for 1 h, left for 24 h, filtered on Whatman paper, without heating. Test concentrations were obtained by diluting these stocks. How the final acid concentration was kept at 1.5 M is not documented (adding the 1 M stock to 1.5 M HCl would give about 1.49 M at 1000 mg/L). Concentrations (mg/L) are therefore plant powder equivalents (nominal loading: 40 g of powder per litre of initial solvent; the filtrate volume was not recorded), not measured dry extract.

**Test conditions.** 50 mL of solution per coupon, not replaced during the 24 h. Room temperature (not recorded). One coupon per condition, no independent replicates. The same blank values are reported for both extracts.

Mass loss was measured on the same coupon at each step: removed at 4, 8, 12, 16, 20 and 24 h, washed, scrubbed with an abrasive pad, weighed and reimmersed (as recalled by the repository author; the thesis text mentions a soft toothbrush). Values are therefore cumulative, and scrubbing may remove some metal and disturb the inhibitor film. Time points are not independent, and the metal lost to scrubbing alone was not measured.

## Main gravimetric results (4 h, single coupon per condition)
| Extract | Highest tested efficiency at | Inhibition efficiency |
|---|---|---|
| Ginger | 800 mg/L | 73.5 % |
| Turmeric | 1000 mg/L | 89.2 % |

The response is not monotonic with concentration for either extract. Without replicates these values do not establish an optimum or a difference between the two extracts. Rates after 4 h are cumulative averages, not instantaneous rates.

Mass losses were recorded to 0.01 g. At the lowest values (0.02 g) this gives a wide uncertainty: turmeric at 1000 mg/L, 4 h, lies roughly between 86 and 92 %. Raw mass losses and areas are included for both extracts and the blank (`data/mass_loss_*_raw.csv`). All ginger rates in the thesis match them.

## Polarization (checked against VoltaMaster 4 screenshots and reports, 8 May 2023)
The tabulated Ecorr, Rp, Tafel slopes and icorr match the instrument reports. The scans ran from -200 to +500 mV (blank) and -100 to +600 mV (inhibitor), not over the range stated in the thesis protocol.

Read the inhibition efficiencies (99.2 % ginger, 99.6 % turmeric) with caution: the turmeric curve is very noisy, with several current minima, and the Tafel results depend on the fitting window (two fits of the blank give icorr of 14.1 and 14.4 uA/cm2, and a cathodic slope of -22 and -33 mV/decade; values from the two instrument text reports).

Full polarization and OCP curves for the three conditions were extracted from the original VoltaLab `.CRV` files (`data/pol_*.csv`, `data/ocp_*.csv`, figure `figures/electrochemistry_raw.png`). They show:
- A potential step of 2.4 mV every 2.4 s, that is a scan rate of 1 mV/s (60 mV/min), not the 10 mV/min stated in the thesis.
- With turmeric, current densities stay below 0.25 uA/cm2, change in steps of 10 nA and cross zero several times. The signal is at the resolution limit of the recording, so the Tafel fit, Rp and the 99.6 % efficiency are **not reliable**.
- The ginger curve is smoother, but its currents are also very low (median about 0.5 uA/cm2).
- Why the currents collapse and Ecorr differs from OCP is not known. Electrode contact, reference electrode and exposed area should be checked.

The corrosion rate from icorr uses a density of 7.85 g/cm3 (the instrument used 7.8) and an equivalent weight of 27.92 g.

## Run
    pip install -r requirements.txt
    python src/analyze.py

## Known limitations and open questions
1. **Langmuir fit.** Surface coverage is assumed equal to efficiency/100; it was not measured. With all five concentrations at 4 h, the fit is poor (R2 = 0.39 ginger, 0.12 turmeric, with a negative slope for turmeric). The thesis values of Kads and free energy of adsorption are not reproduced.
2. **Gravimetry vs polarization.** The blank corrosion rate is about 34 mm/y by mass loss and 0.17 mm/y by Tafel analysis. The gap is unexplained.
3. **Corrosion potentials.** Ecorr with inhibitor (+378 and +51 mV) is far from the open circuit values (about -130 and -191 mV, see `data/ocp_*.csv`). The positive Ecorr shift does not support the thesis classification as cathodic inhibitors, and the data are not sufficient to classify either extract.
4. **Immersion time.** Mass loss was measured cumulatively at 4, 8, 12, 16, 20 and 24 h. The thesis protocol says all tests lasted 4 h, and its table captions say "after 24 hours" although the rows cover 4 to 24 h.
5. **Units.** Rates are labelled mg/cm2.h in one table; the values are consistent with g/cm2.h.
6. **One value differs from the original spreadsheet.** Turmeric, 400 mg/L, 16 h: the spreadsheet gives a rate of 0.002464 g/cm2.h and an efficiency of -1.25 %; the thesis table gives 0.002422 and +0.43 %. The spreadsheet value follows from the recorded mass loss (0.60 g).

## Proposed protocol for a repeat study
These steps have not been performed. They address the limitations listed above.

1. **Extracts.** Prepare them in the test acid (1.5 M HCl). Evaporate a measured volume of filtrate to determine the dry extract content, and report concentrations on that basis.
2. **Mass loss.** Use a separate coupon for each concentration and immersion time, in triplicate. Weigh to 0.1 mg and report the mean and standard deviation.
3. **Cleaning.** Follow ASTM G1 and clean an uncorroded control coupon to measure the metal removed by cleaning.
4. **Test conditions.** Control and record the temperature. Increase the solution volume: 50 mL for about 15 cm2 is about 3 mL/cm2, well below the minimum ratios cited in ASTM G31 (20 to 40 mL/cm2).
5. **Electrochemistry.** Record the exposed electrode area, let the open circuit potential stabilize, scan slowly (for example 10 mV/min) with a current range suited to the signal, and run each condition at least three times. Check the electrical contact and the reference electrode before each run.
6. **Complementary methods.** Electrochemical impedance spectroscopy to compare with the polarization results; surface analysis (SEM) and chemical characterization of the extracts (for example HPLC) before proposing a mechanism.
