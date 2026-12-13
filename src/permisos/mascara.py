"""
Isomorfismo φ: (P(U), △) → (Z₂ⁿ, ⊕) (Proposición 5).

Cada subconjunto de U = {u₀, ..., uₙ₋₁} se codifica como el entero cuyo bit i
vale 1 si y solo si uᵢ pertenece al subconjunto.
"""

from typing import Iterable

from .conjunto import ConjuntoPermisos


class Universo:
    """Universo finito U con un orden fijo de sus elementos (Definición 1)."""

    def __init__(self, permisos: Iterable[str]):
        self.permisos = []
        vistos = ConjuntoPermisos()
        for p in permisos:
            if p not in vistos:
                vistos.agregar(p)
                self.permisos.append(p)

    def __len__(self) -> int:
        return len(self.permisos)

    def a_mascara(self, a: ConjuntoPermisos) -> int:
        """φ(A) = Σ 2^i para cada i con uᵢ ∈ A."""
        mascara = encontrados = 0
        for i, p in enumerate(self.permisos):
            if p in a:
                mascara |= 1 << i
                encontrados += 1
        if encontrados != len(a):
            raise ValueError("el conjunto contiene permisos que no están en U")
        return mascara

    def a_conjunto(self, mascara: int) -> ConjuntoPermisos:
        """φ⁻¹(m) = {uᵢ | el bit i de m es 1}."""
        if not 0 <= mascara < 1 << len(self):
            raise ValueError("la máscara no representa un subconjunto de U")
        return ConjuntoPermisos(
            p for i, p in enumerate(self.permisos) if mascara >> i & 1)
