# Experimental f-orbital support in SWAN

This branch extends `feature/tb-mbj-xc` with an opt-in orbital alphabet for
symmetry-adapted Wannier projections. **It is not yet validated for production
f-electron SOC calculations.**

## Usage

For the existing s/p/d behavior (unchanged default):

```bash
swan material.cif --alphabet shells --orbitals spd
```

For all angular-momentum shells up to f:

```bash
swan material.cif --alphabet shells --orbitals spdf --add-soc True
```

A smaller alphabet can be advantageous in f-electron materials:

```bash
swan material.cif --alphabet isotypic --orbitals df
```

The CLI choice controls **trial orbital character**, not which electrons
are treated as valence in GPAW. For a real f-electron material, inspect the
GPAW PAW setup to ensure bound f partial waves and the appropriate valence
electrons are present.

## Implemented

- `--orbitals` is threaded through the main EBR workflow and PDOS-based
  selection path; defaults to `spd`.
- EBR trial projections and per-shell symmetry components now follow the
  specified shell alphabet, including the 7-dimensional f representation.
- The hybrid projector generator receives the same selected shells.
- GPAW-to-WannierBerri harmonic conversion supports requested `l=3`, while
  retaining `lmax=2` as its default to protect existing s/p/d workflows.
- PDOS candidates are generated using bound PAW channels available in each
  GPAW setup rather than an assumed principal quantum number.
- Added basic shell, harmonic conversion, and f-representation tests in
  `test/test_f_orbitals.py`.

## Still to validate / develop

1. **Orbital conventions.** Run
   `python -m pytest -q test/test_f_orbitals.py` in the actual
   `autowan_libxc` environment with the user's editable WannierBerri fork.
   Any f-harmonic mapping or rotation failure is a hard blocker.
2. **Physical f datasets.** Check the PAW setup's bound `l=3` channels;
   characterize whether 4f states were frozen into the core. A seven-orbital
   projection set cannot recover valence f bands absent from DFT.
3. **EBR cost and site selection.** Currently `--orbitals spdf` builds an
   f-shell candidate at **every selected Wyckoff orbit**. For mixed-element
   systems this grows the candidate manifold substantially; a future
   per-species/per-site alphabet should narrow f to relevant sites.
4. **Band coverage and windows.** An f shell adds seven scalar Wannier
   functions per site. Ensure NSCF includes enough bands, and the
   frozen/outer windows include the relevant f manifold. Degenerate or
   narrow f bands may need revised thresholds.
5. **Hybridization.** Verify f-containing hybrid and isotypic decomposition
   numerically (orthogonality, covariance, correct ranks). If necessary,
   first run `--alphabet shells` to avoid geometric hybrid blocks.
6. **SOC validation.** The existing WannierBerri SOC implementation applies
   SOC after scalar-relativistic Wannierization. For f elements, compare
   spinful interpolated bands against an independent fully relativistic
   reference. Check dimension (14 per f shell), eigenvalue splittings,
   time-reversal/inversion constraints, and orbital/spin ordering.
   These checks are **not** performed by the new unit tests.
7. **Known additional limitation.** The PDOS selector still chooses only
   one principal-`n` channel for each angular momentum; multiple radial
   channels at the same site require further work if both must be retained.
8. **Regression.** Verify existing s/p/d examples and TB09 routes to ensure
   the new optional alphabet did not change their results.

This branch is a starting point for f-shell Wannierization, not a claim that
arbitrary rare-earth or actinide f systems are already numerically reliable.
