#!/bin/bash
Q=$Q
. $Q/tools/env.sh
W=/home/quantumsw/wrap/seeded.py
N=/home/quantumsw/wrap/nbrun.py
for n in jordan_wigner_and_bravyi_kitaev_transforms bosonic_operators binary_code_transforms circuits_1_basis_change circuits_2_diagonal_coulomb_trotter circuits_3_arbitrary_basis_trotter; do
  $Q/tools/both.sh of-$n $W $N $OF/docs/tutorials/$n.ipynb
done
# cell 34 of intro_to_openfermion asks pubchem.ncbi.nlm.nih.gov for methane's geometry: no network here, so skipped
EXTRA=NB_SKIP=geometry_from_pubchem $Q/tools/both.sh of-intro_to_openfermion $W $N $OF/docs/tutorials/intro_to_openfermion.ipynb
echo BATCH-DONE
