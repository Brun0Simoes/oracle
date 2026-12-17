"""Comparação temporal da Mega-Sena e da Lotofácil."""
import os
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / ".deps-v3"))
for k in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"):
    os.environ[k] = "1"

SAIDA = RAIZ / "saida" / "v3"
SEMENTE = 20261216
