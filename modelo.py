"""Grupos, usuarios y gestor con historial de cambios reversibles."""

from dataclasses import dataclass, field
from typing import List, Tuple

from .conjunto import ConjuntoPermisos


@dataclass
class Grupo:
    """Grupo o rol G con su conjunto de permisos P(G) (Definición 2)."""
    nombre: str
    permisos: ConjuntoPermisos


@dataclass
class Usuario:
    """Usuario u con sus grupos G(u) (Definición 3)."""
    nombre: str
    grupos: List[Grupo] = field(default_factory=list)

    def asignar(self, grupo: Grupo) -> None:
        if all(g.nombre != grupo.nombre for g in self.grupos):
            self.grupos.append(grupo)

    def retirar(self, nombre: str) -> None:
        self.grupos = [g for g in self.grupos if g.nombre != nombre]

    def efectivos_union(self) -> ConjuntoPermisos:
        """E∪(u): permisos que otorga al menos un grupo."""
        resultado = ConjuntoPermisos()
        for g in self.grupos:
            resultado = resultado.union(g.permisos)
        return resultado

    def efectivos_interseccion(self) -> ConjuntoPermisos:
        """E∩(u): permisos que otorgan todos los grupos; ∅ si no hay grupos."""
        if not self.grupos:
            return ConjuntoPermisos()
        resultado = self.grupos[0].permisos
        for g in self.grupos[1:]:
            resultado = resultado.interseccion(g.permisos)
        return resultado


def cota_inclusion_exclusion(conjuntos: List[ConjuntoPermisos]) -> Tuple[int, int, bool]:
    """Devuelve (Σ|Aᵢ|, |∪Aᵢ|, disjuntos dos a dos) para contrastar la Prop. 2."""
    suma = sum(len(a) for a in conjuntos)
    union = ConjuntoPermisos()
    for a in conjuntos:
        union = union.union(a)
    disjuntos = all(
        len(conjuntos[i].interseccion(conjuntos[j])) == 0
        for i in range(len(conjuntos)) for j in range(i + 1, len(conjuntos)))
    return suma, len(union), disjuntos


@dataclass
class Cambio:
    """Cambio D aplicado a un grupo: P(G) ← P(G) △ D."""
    numero: int
    grupo: str
    delta: ConjuntoPermisos
    revertido: bool = False


class Gestor:
    """
    Administra los grupos y registra cada cambio como un elemento D del grupo
    abeliano (P(U), △). Por la Proposición 4, volver a operar con D lo revierte,
    aunque después se hayan aplicado otros cambios.
    """

    def __init__(self):
        self.grupos: List[Grupo] = []
        self.historial: List[Cambio] = []

    def crear_grupo(self, nombre: str, permisos=()) -> Grupo:
        if any(g.nombre == nombre for g in self.grupos):
            raise ValueError(f"ya existe el grupo {nombre}")
        grupo = Grupo(nombre, ConjuntoPermisos(permisos))
        self.grupos.append(grupo)
        return grupo

    def grupo(self, nombre: str) -> Grupo:
        for g in self.grupos:
            if g.nombre == nombre:
                return g
        raise KeyError(nombre)

    def fijar_permisos(self, nombre: str, nuevos: ConjuntoPermisos) -> Cambio:
        """Lleva P(G) al valor pedido y guarda D = P(G) △ nuevos."""
        grupo = self.grupo(nombre)
        delta = grupo.permisos.diferencia_simetrica(nuevos)
        grupo.permisos = grupo.permisos.diferencia_simetrica(delta)
        cambio = Cambio(len(self.historial) + 1, nombre, delta)
        self.historial.append(cambio)
        return cambio

    def otorgar(self, nombre: str, *permisos: str) -> Cambio:
        actual = self.grupo(nombre).permisos
        return self.fijar_permisos(nombre, actual.union(ConjuntoPermisos(permisos)))

    def revocar(self, nombre: str, *permisos: str) -> Cambio:
        actual = self.grupo(nombre).permisos
        return self.fijar_permisos(nombre, actual.diferencia(ConjuntoPermisos(permisos)))

    def revertir(self, numero: int) -> None:
        """Cancela el cambio número k operando otra vez con D_k (D △ D = ∅)."""
        if not 1 <= numero <= len(self.historial):
            raise ValueError(f"no existe el cambio {numero}")
        cambio = self.historial[numero - 1]
        if cambio.revertido:
            raise ValueError(f"el cambio {numero} ya fue revertido")
        grupo = self.grupo(cambio.grupo)
        grupo.permisos = grupo.permisos.diferencia_simetrica(cambio.delta)
        cambio.revertido = True
