"""
Conjunto finito de permisos sobre una tabla hash propia.

No se usa set, frozenset ni dict: la tabla es una lista de cubetas
(encadenamiento separado) y la función hash es polinomial. Así cada operación
del álgebra de conjuntos puede leerse y analizarse en el código del grupo.
"""

from typing import Iterable, Iterator

BASE = 131                     # 257 = 2^8 + 1 agrupaba las claves en pocas cubetas
PRIMO = 2_147_483_647          # 2^31 - 1, primo de Mersenne
CUBETAS_INICIALES = 8
CARGA_MAXIMA = 0.75


def hash_polinomial(texto: str) -> int:
    """h(s) = (s1*b^(m-1) + ... + sm) mod p, evaluado con la regla de Horner."""
    h = 0
    for octeto in texto.encode("utf-8"):
        h = (h * BASE + octeto) % PRIMO
    return h


class ConjuntoPermisos:
    """Subconjunto finito A de U (Definición 2)."""

    def __init__(self, elementos: Iterable[str] = ()):
        self._cubetas = [[] for _ in range(CUBETAS_INICIALES)]
        self._n = 0
        for e in elementos:
            self.agregar(e)

    # --- tabla hash -------------------------------------------------------
    def _cubeta(self, permiso: str) -> list:
        return self._cubetas[hash_polinomial(permiso) % len(self._cubetas)]

    def _redimensionar(self) -> None:
        anteriores = self._cubetas
        self._cubetas = [[] for _ in range(2 * len(anteriores))]
        for cubeta in anteriores:
            for p in cubeta:
                self._cubeta(p).append(p)

    def agregar(self, permiso: str) -> None:
        cubeta = self._cubeta(permiso)
        if permiso in cubeta:          # un conjunto no repite elementos
            return
        cubeta.append(permiso)
        self._n += 1
        if self._n > CARGA_MAXIMA * len(self._cubetas):
            self._redimensionar()

    def __contains__(self, permiso: str) -> bool:
        return permiso in self._cubeta(permiso)

    def __iter__(self) -> Iterator[str]:
        for cubeta in self._cubetas:
            yield from cubeta

    def __len__(self) -> int:
        return self._n

    # --- relaciones -------------------------------------------------------
    def es_subconjunto(self, otro: "ConjuntoPermisos") -> bool:
        """A ⊆ B  ⇔  ∀x (x ∈ A → x ∈ B)."""
        return all(x in otro for x in self)

    def __eq__(self, otro: object) -> bool:
        """Extensionalidad: A = B  ⇔  A ⊆ B y |A| = |B| (conjuntos finitos)."""
        if not isinstance(otro, ConjuntoPermisos):
            return NotImplemented
        return len(self) == len(otro) and self.es_subconjunto(otro)

    __hash__ = None  # es mutable

    # --- operaciones ------------------------------------------------------
    def union(self, otro: "ConjuntoPermisos") -> "ConjuntoPermisos":
        """A ∪ B = {x | x ∈ A ∨ x ∈ B}.  Θ(|A| + |B|) esperado."""
        resultado = ConjuntoPermisos(self)
        for x in otro:
            resultado.agregar(x)
        return resultado

    def interseccion(self, otro: "ConjuntoPermisos") -> "ConjuntoPermisos":
        """A ∩ B = {x | x ∈ A ∧ x ∈ B}.  O(min(|A|, |B|)) esperado."""
        menor, mayor = (self, otro) if len(self) <= len(otro) else (otro, self)
        return ConjuntoPermisos(x for x in menor if x in mayor)

    def diferencia(self, otro: "ConjuntoPermisos") -> "ConjuntoPermisos":
        """A − B = {x | x ∈ A ∧ x ∉ B}.  O(|A|) esperado."""
        return ConjuntoPermisos(x for x in self if x not in otro)

    def diferencia_simetrica(self, otro: "ConjuntoPermisos") -> "ConjuntoPermisos":
        """A △ B = (A − B) ∪ (B − A).  Θ(|A| + |B|) esperado."""
        return self.diferencia(otro).union(otro.diferencia(self))

    def __repr__(self) -> str:
        return "{" + ", ".join(sorted(self)) + "}"
