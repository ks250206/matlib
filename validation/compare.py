"""Independent small reference problems. Run from the repository root on Linux."""

import json
import contextlib
import sys
import math
import os
import resource
import subprocess
import time
from importlib.metadata import version
from pathlib import Path

os.environ["PYBAMM_DISABLE_TELEMETRY"] = "true"
import numpy as np
import pybamm
import spglib
from ase import Atoms
from ase.calculators.lj import LennardJones
from impedance.models.circuits import CustomCircuit
from pycalphad import Database, calculate
from pymatgen.core import Lattice

root = Path(__file__).resolve().parent
tdb = (root / "src/main.shiki").read_text().split('"""')[1]
ref = {"spacing_A": Lattice.hexagonal(3, 5).d_hkl((1, 2, 3))}
with contextlib.redirect_stdout(sys.stderr):
    from GSASII import GSASIIlattice as lattice
ref["two_theta_deg"] = lattice.getPeakPos(
    "PXC", {"Lam": 1.5406, "Zero": 0.0}, ref["spacing_A"]
)
ar = Atoms("Ar2", positions=[[0, 0, 0], [0, 0, 4.2]])
ar.calc = LennardJones(sigma=3.4, epsilon=0.0104, rc=10)
# ASE shifts the potential to zero at the cutoff. Restore the unshifted convention.
ref["pair_eV"] = ar.get_potential_energy() + 4 * 0.0104 * (0.34**12 - 0.34**6)
circuit = CustomCircuit("p(R0,C0)", initial_guess=[10.0, 0.001])
z = circuit.predict(np.array([5.0]), use_initial=True)[0]
ref.update(real_ohm=z.real, imag_ohm=z.imag)
model = pybamm.BaseModel()
q = pybamm.Variable("Q")
model.rhs = {q: pybamm.Scalar(1.25 / 3600)}
model.initial_conditions = {q: pybamm.Scalar(0)}
model.variables = {"Q": q}
ref["discharge_Ah"] = (
    pybamm.Simulation(model, solver=pybamm.IDAKLUSolver())
    .solve([0, 1800])["Q"]
    .entries[-1]
)
ref["mix_J_mol"] = calculate(
    Database(tdb),
    ["AL", "CU"],
    "LIQUID",
    T=1000,
    P=101325,
    points=np.array([[0.25, 0.75]]),
).GM.values.item()
start = time.perf_counter()
output = subprocess.check_output(["shiki", "run", str(root), "--locked"], text=True)
elapsed = time.perf_counter() - start
peak = resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss
actual = {key: float(value) for key, value in (s.split() for s in output.splitlines())}
ref["hall"] = 523
ref["operations"] = len(spglib.get_symmetry_from_database(523)["rotations"])
if ref.keys() != actual.keys():
    raise ValueError("reference and output fields differ")
results = {}
for name, expected in ref.items():
    # pycalphad uses a rounded gas constant.
    tolerance = 1e-5 if name == "mix_J_mol" else 1e-9
    if not math.isclose(actual[name], expected, rel_tol=tolerance, abs_tol=1e-12):
        raise ValueError((name, actual[name], expected))
    results[name] = dict(
        shiki=actual[name], reference=float(expected), relative_tolerance=tolerance
    )
print(
    json.dumps(
        dict(
            results=results,
            gsas_ii=subprocess.check_output(
                ["git", "-C", str(Path(lattice.__file__).parent), "rev-parse", "HEAD"],
                text=True,
            ).strip(),
            cli=subprocess.check_output(["shiki", "--version"], text=True).strip(),
            seconds_including_compile=elapsed,
            peak_child_rss_kib=peak,
            packages={
                p: version(p)
                for p in (
                    "numpy",
                    "ase",
                    "pymatgen",
                    "pycalphad",
                    "pybamm",
                    "spglib",
                    "impedance",
                )
            },
        ),
        indent=2,
    )
)
# Optional performance gates for a dedicated runner. The workload includes compilation.
for key, measured in (("MAX_SECONDS", elapsed), ("MAX_RSS_KIB", peak)):
    if key in os.environ and measured > float(os.environ[key]):
        raise SystemExit(f"{key} exceeded: {measured}")
