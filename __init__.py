"""Núcleo del gestor de permisos de acceso basado en teoría de conjuntos."""

from .conjunto import ConjuntoPermisos
from .mascara import Universo
from .modelo import Gestor, Grupo, Usuario, cota_inclusion_exclusion

__all__ = ["ConjuntoPermisos", "Universo", "Gestor", "Grupo", "Usuario",
           "cota_inclusion_exclusion"]
