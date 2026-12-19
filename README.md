# SWAN - Symmetry-adapated Wannier AutomatisatioN
This is experimental package to create an automated workflow for wannierisation using SAW. Two different approaches are used, the first one based on https://github.com/TMM-TUDA/Automatic-wannier-flowand and the afferent paper by Zhang et al., adding computation of hybrids to pick correct symemtry gauge.  The second approach is based one the ```EBRsearcher``` implementation in WannierBerri, see https://tutorial.wannier-berri.org/tutorials/7_find_projections/find_projections.html. This code is mainly a python wrap-up of GPAW and WannierBerri, implementing new functionalities.

The code also implements various utilities that may be useful for general use of wannierization, such as automated symmetry-adapted determination of real and reciprocal grids and symmetrization of orbitals.

A tutorial presenting the main functionalities is given : ```tutorial.ipynb```.

## Repo structure
```
swan/
|
|-test/
|   |-Si2/
|   |   |-Si2.cif
|   |   |-Si2-wannierized_bands.png
|   |-...
|
|-src/swan
|       |-auto_proj_and_window.py
|       |-dft.py
|       |-extend_proj_set.py
|       |-main.py
|       |-utils.py
|       |-wannier.py
|       |-symmetry.py
|       |-ebr
|       |   |-ebr_method.py
|       |   |-...
|       |-projectability
|       |   |-...
|       |-utils
|       |   |-utils.py
|       |   |-...
|
|-create_input_files.py
|-run_all_tests.sh
```
- ```test```: contains folder for different crystals used as tests, each one with a .cif input and a .png plot containing the comparison between the Wannier interpolated bands and the DFT ones
- ```main.py``` : contains the core pipeline
- ```dft.py``` contains the automatized SCF and NSCF computations
- ```wannier.py``` contains the wannierization and band interpolation step
- ```auto_proj_and_windows.py``` contains the implementation of the algorithm of Zhang (pDOS approach) for finding the energy windows and the projections, called in ```main.py```
- ```ebr/ebr_method.py``` contains the implementation of the EBRsearcher approach for finding the projection set. Other files of ```ebr``` contain implementation of the validation procedure and logging
- ```projectability``` : contains different test implementation for a pDOS that is more performant than GPAW's ```get_orbital_ldos```. A more mature one will be developped separately
- ```utils/utils.py``` : contains utility functions, such as the argument parser and the determination of the crystal system
- ```create_input_files``` can be used to create .cif inputs from a python ASE Atoms object declaration
- ```run_all_tests.sh``` : utility script for  running multiple tests consecutively. The tests that will be ran are written in the first lines (can be modified)
## How to use 
Input: a .cif file containing the structure of the crystal of interest (can be generated via python in ```create_input_files.py```) 
Optional inputs : run with --help to get their description.

## How to run

If you are using uv simply run ```uv run swan <input.cif>```

If you use a standard pip managed python, create a venv with the provided requirements.txt, activate it and run ```python3 -m swan <input.cif>```

If you have an MPI-enabled installation of GPAW (to check : ```gpaw info```), you can run the code with ```mpirun -np <number of processes>``` to allow parallelization over multiple cores. 
Outputs: logs and output files, including a plot of the bands appear in ```test/<chemical formula>```

See ```tutorial.ipynb``` for a more detailed description of the use of the code.
A few successful examples can be seen in ```test```, where different materials are stored with input files and png result.

## Limitations

This is a work in progress, and it does not generalize well to all materials at the moment. It is also not fully optimized, being more slow than needed.


## Optional f-orbital projections (experimental)

The EBR projection search now accepts `--orbitals` with a subset of the real
s/p/d/f shells. The default `spd` preserves the previous search; to include
seven real f harmonics per site, use for example:

```bash
swan material.cif --alphabet shells --orbitals spdf --add-soc True
# Or test f only, without EBR hybridisation:
swan material.cif --alphabet shells --orbitals f
```

The switch also reaches the optional `--pdos`-based projection selector.
That selector only examines angular-momentum channels present as *bound*
partial waves in the selected GPAW PAW setups. A missing f channel therefore
cannot be recovered by requesting `--orbitals spdf`: inspect the PAW setup,
and use an appropriate dataset if f states are physically relevant.

Note: the EBR alphabet applies shells to the selected Wyckoff sites; specifying
`spdf` can dramatically expand the projection search. This is especially
expensive with `shells+hyb` or `isotypic+hyb`. Start with `--alphabet shells`
for a diagnostic run and check the candidate count, rank, energy windows,
Wannier spreads, and band interpolation near the Fermi level.

Run the f-convention checks with the *same* WannierBerri fork and GPAW build
used for the full calculation:

```bash
python -m pytest -q test/test_f_orbitals.py
```

These checks verify shell dimensions, GPAW-to-WannierBerri real-harmonic
mapping and real f-harmonic rotations; they do **not** establish successful
material-specific f-band Wannierisation or SOC. Validate against GPAW bands
(and against a direct spinor/SOC reference where appropriate). Post-SCF SOC is
not the same as a fully self-consistent relativistic DFT calculation. The
current shell selection distinguishes orbital angular momentum l, not multiple
radial f channels (different n at the same site). f shells on empty Wyckoff
positions are mathematically allowed but need physical scrutiny.
