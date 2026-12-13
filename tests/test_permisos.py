"""
Banco de pruebas. Ejecutar desde la raíz del proyecto: pytest

Las pruebas test_propN_* comprueban la Proposición N del informe. Donde el
universo es pequeño se recorren todos los casos, no una muestra.
"""

from itertools import permutations, product

import pytest

from permisos import (ConjuntoPermisos, Gestor, Universo, Usuario, Grupo,
                      cota_inclusion_exclusion)
from permisos.conjunto import hash_polinomial
from servidor import aplicar_delta, calcular

C = ConjuntoPermisos
VACIO = C()
U4 = Universo(["leer", "escribir", "publicar", "borrar"])
PARTES = [U4.a_conjunto(m) for m in range(16)]     # P(U) completo, |U| = 4


# --- Ejemplo mínimo resuelto a mano (sección 5.2 del informe) -------------

def test_ejemplo_minimo_calculado_a_mano():
    editor = Grupo("Editor", C(["leer", "escribir", "publicar"]))
    soporte = Grupo("Soporte", C(["leer", "responder_tickets"]))
    ana = Usuario("ana", [editor, soporte])
    assert ana.efectivos_union() == C(["leer", "escribir", "publicar", "responder_tickets"])
    assert ana.efectivos_interseccion() == C(["leer"])
    assert editor.permisos.diferencia(soporte.permisos) == C(["escribir", "publicar"])
    assert editor.permisos.diferencia_simetrica(soporte.permisos) == C(
        ["escribir", "publicar", "responder_tickets"])
    assert cota_inclusion_exclusion([editor.permisos, soporte.permisos]) == (5, 4, False)
    u = Universo(["leer", "escribir", "publicar", "responder_tickets"])
    assert u.a_mascara(editor.permisos) == 0b0111
    assert u.a_mascara(soporte.permisos) == 0b1001
    assert 0b0111 ^ 0b1001 == 0b1110


# --- Las operaciones coinciden con su definición, elemento a elemento -----

def test_operaciones_segun_definicion():
    for a, b in product(PARTES, repeat=2):
        for x in U4.permisos:
            assert (x in a.union(b)) == (x in a or x in b)
            assert (x in a.interseccion(b)) == (x in a and x in b)
            assert (x in a.diferencia(b)) == (x in a and x not in b)
            assert (x in a.diferencia_simetrica(b)) == ((x in a) != (x in b))


# --- Proposición 1 ---------------------------------------------------------

def test_prop1_union_conmutativa_y_asociativa():
    for a, b in product(PARTES, repeat=2):
        assert a.union(b) == b.union(a)
    for a, b, c in product(PARTES, repeat=3):
        assert a.union(b).union(c) == a.union(b.union(c))


def test_prop1_orden_de_asignacion_irrelevante():
    grupos = [Grupo(str(i), C(p)) for i, p in enumerate(
        [["leer", "escribir"], ["leer", "publicar"], ["borrar"], []])]
    esperado = Usuario("u", grupos).efectivos_union()
    for orden in permutations(grupos):
        assert Usuario("u", list(orden)).efectivos_union() == esperado


# --- Proposición 2 ---------------------------------------------------------

def test_prop2_cota_e_igualdad_solo_si_disjuntos():
    for terna in product(PARTES, repeat=3):
        suma, union, disjuntos = cota_inclusion_exclusion(list(terna))
        assert union <= suma
        assert (union == suma) == disjuntos


# --- Proposición 3 ---------------------------------------------------------

def test_prop3_grupo_abeliano():
    for a in PARTES:
        assert a.diferencia_simetrica(VACIO) == a            # neutro
        assert a.diferencia_simetrica(a) == VACIO            # inverso propio
    for a, b in product(PARTES, repeat=2):
        assert a.diferencia_simetrica(b) in PARTES           # cerradura
        assert a.diferencia_simetrica(b) == b.diferencia_simetrica(a)
    for a, b, c in product(PARTES, repeat=3):
        assert (a.diferencia_simetrica(b).diferencia_simetrica(c)
                == a.diferencia_simetrica(b.diferencia_simetrica(c)))


def test_la_union_no_admite_inversos():
    """Contraste: solo ∅ tiene inverso para ∪, por eso no sirve para revertir."""
    for a in PARTES:
        assert any(a.union(b) == VACIO for b in PARTES) == (len(a) == 0)


# --- Proposición 4 ---------------------------------------------------------

def test_prop4_revertir_en_cualquier_orden():
    for orden in permutations([1, 2, 3, 4]):
        g = Gestor()
        g.crear_grupo("G", ["leer", "escribir"])
        g.otorgar("G", "publicar", "leer")
        g.revocar("G", "escribir", "publicar")
        g.otorgar("G", "borrar", "escribir")
        g.revocar("G", "leer")
        for k in orden:
            g.revertir(k)
        assert g.grupo("G").permisos == C(["leer", "escribir"])


def test_prop4_revertir_un_cambio_intermedio_conserva_los_demas():
    g = Gestor()
    g.crear_grupo("Editor", ["leer", "escribir", "publicar"])
    g.revocar("Editor", "publicar")
    g.otorgar("Editor", "archivar")
    g.revertir(1)
    assert g.grupo("Editor").permisos == C(["leer", "escribir", "publicar", "archivar"])


def test_prop4_limite_cambios_solapados():
    """Observación 3: si D1 y D2 comparten un permiso, revertir D1 lo conmuta."""
    g = Gestor()
    g.crear_grupo("G", ["leer", "publicar"])
    g.revocar("G", "publicar")
    g.otorgar("G", "publicar")
    g.revertir(1)
    assert g.grupo("G").permisos == C(["leer"])


def test_otorgar_un_permiso_existente_no_genera_delta():
    """Si D incluyera 'leer', revertir lo borraría aunque ya estaba antes."""
    g = Gestor()
    g.crear_grupo("G", ["leer"])
    cambio = g.otorgar("G", "leer")
    assert cambio.delta == VACIO
    g.revertir(1)
    assert g.grupo("G").permisos == C(["leer"])


# --- Proposición 5 ---------------------------------------------------------

def test_prop5_isomorfismo_con_z2n():
    for m in range(16):
        assert U4.a_mascara(U4.a_conjunto(m)) == m           # biyección
    for a, b in product(PARTES, repeat=2):
        fa, fb = U4.a_mascara(a), U4.a_mascara(b)
        assert U4.a_mascara(a.diferencia_simetrica(b)) == fa ^ fb
        assert U4.a_mascara(a.union(b)) == fa | fb
        assert U4.a_mascara(a.interseccion(b)) == fa & fb


# --- Casos de borde --------------------------------------------------------

def test_borde_conjunto_vacio_y_universo():
    todo = PARTES[15]
    assert VACIO.union(VACIO) == VACIO
    assert todo.interseccion(VACIO) == VACIO
    assert todo.diferencia(todo) == VACIO
    assert cota_inclusion_exclusion([]) == (0, 0, True)
    assert Universo([]).a_mascara(VACIO) == 0


def test_borde_usuario_sin_grupos_y_con_un_grupo():
    u = Usuario("u")
    assert u.efectivos_union() == VACIO == u.efectivos_interseccion()
    g = Grupo("G", C(["leer"]))
    u.asignar(g)
    u.asignar(g)
    assert len(u.grupos) == 1
    assert u.efectivos_union() == u.efectivos_interseccion() == C(["leer"])
    u.retirar("G")
    assert u.grupos == []


def test_borde_colisiones_y_redimension():
    nombres = [f"p{i}" for i in range(1000)]
    a = C(nombres + nombres)
    assert len(a) == 1000
    assert all(n in a for n in nombres) and "p1000" not in a
    # dos cadenas que caen en la misma cubeta inicial deben convivir
    x, y = next((x, y) for x in nombres for y in nombres
                if x < y and hash_polinomial(x) % 8 == hash_polinomial(y) % 8)
    assert len(C([x, y])) == 2


def test_hash_reparte_las_claves():
    """Regresión: con base 257 una cubeta llegaba a 30 elementos."""
    a = C(f"permiso_{i}" for i in range(8000))
    assert max(len(cubeta) for cubeta in a._cubetas) <= 8


def test_revocar_en_un_grupo_no_afecta_a_otro():
    g = Gestor()
    g.crear_grupo("A", ["leer", "escribir"])
    g.crear_grupo("B", ["escribir"])
    g.revocar("A", "escribir")
    assert g.grupo("A").permisos == C(["leer"])
    assert g.grupo("B").permisos == C(["escribir"])


def test_errores_controlados():
    g = Gestor()
    g.crear_grupo("G")
    with pytest.raises(ValueError):
        g.crear_grupo("G")
    with pytest.raises(KeyError):
        g.otorgar("X", "leer")
    for k in (0, 5):
        with pytest.raises(ValueError):
            g.revertir(k)
    g.otorgar("G", "leer")
    g.revertir(1)
    with pytest.raises(ValueError):
        g.revertir(1)
    with pytest.raises(ValueError):
        U4.a_mascara(C(["desconocido"]))
    with pytest.raises(ValueError):
        U4.a_conjunto(16)


# --- La interfaz usa el núcleo --------------------------------------------

def test_servidor_calcula_con_el_nucleo():
    r = calcular({"grupos": [["leer", "escribir"], ["leer"]]})
    assert r == {"union": ["escribir", "leer"], "interseccion": ["leer"],
                 "suma": 3, "tam_union": 2, "disjuntos": False}
    despues = aplicar_delta({"permisos": ["leer"], "delta": ["borrar"]})["permisos"]
    assert aplicar_delta({"permisos": despues, "delta": ["borrar"]})["permisos"] == ["leer"]
