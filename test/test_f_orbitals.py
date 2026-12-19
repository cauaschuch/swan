"""Checks for the optional f-orbital projection alphabet.

Run with the same GPAW/WannierBerri installation as SWAN:
    python -m pytest -q test/test_f_orbitals.py

These are unit tests; they do not replace a numerical f-material Wannier/SOC
comparison against the underlying DFT bands.
"""

import numpy as np
import pytest


def test_shell_parsing_and_dimensions():
    from swan.symmetry import parse_shells, NAME_OF
    from wannierberri.symmetry import orbitals as wb_orb

    assert parse_shells("spdf") == [0, 1, 2, 3]
    assert parse_shells(("f", "d", "f")) == [2, 3]
    assert [NAME_OF[l] for l in parse_shells("spdf")] == ["s", "p", "d", "f"]
    assert len(wb_orb.orbitals_sets_dic["f"]) == 7
    with pytest.raises(ValueError):
        parse_shells("spdg")


def test_gpaw_to_wannierberri_f_harmonics():
    from swan.symmetry import gpaw_to_wb

    maps = gpaw_to_wb(lmax=3)
    assert set(maps) == {0, 1, 2, 3}
    for l, S in maps.items():
        n = 2 * l + 1
        assert S.shape == (n, n)
        np.testing.assert_allclose(S.T @ S, np.eye(n), atol=1e-8)
        np.testing.assert_allclose(np.abs(S).sum(axis=0), np.ones(n), atol=1e-8)
        np.testing.assert_allclose(np.abs(S).sum(axis=1), np.ones(n), atol=1e-8)


def test_wannierberri_f_rotation_representation():
    from wannierberri.symmetry import orbitals as wb_orb

    Rz = np.array([[0., -1., 0.], [1., 0., 0.], [0., 0., 1.]])
    I = np.eye(3)
    basis = wb_orb.get_orbitals()
    D = basis.rot_orb_basis("f", Rz)
    assert D.shape == (7, 7)
    np.testing.assert_allclose(D.T @ D, np.eye(7), atol=1e-8)
    np.testing.assert_allclose(basis.rot_orb_basis("f", I), np.eye(7), atol=1e-8)


def test_f_angular_momentum_parity():
    # Real f orbitals are odd under inversion: D_l(-I)=(-1)^l I.
    from wannierberri.symmetry import orbitals as wb_orb

    D = wb_orb.get_orbitals().rot_orb_basis("f", -np.eye(3))
    np.testing.assert_allclose(D, -np.eye(7), atol=1e-8)
