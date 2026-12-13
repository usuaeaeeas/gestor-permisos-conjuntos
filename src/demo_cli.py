"""Demostración en consola. Ejecutar: python src/demo_cli.py"""

import sys

from permisos import Gestor, Universo, Usuario, cota_inclusion_exclusion


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    g = Gestor()
    editor = g.crear_grupo("Editor", ["leer", "escribir", "publicar"])
    soporte = g.crear_grupo("Soporte", ["leer", "responder_tickets"])
    junior = g.crear_grupo("Admin-Junior", ["leer", "escribir", "gestionar_usuarios"])
    ana = Usuario("ana", [editor, soporte])
    beto = Usuario("beto", [junior])

    def ver(u):
        print(f"{u.nombre}: E∪ = {u.efectivos_union()}  E∩ = {u.efectivos_interseccion()}")

    print("1. Estado inicial")
    ver(ana)
    ver(beto)
    print("   ana △ beto =", ana.efectivos_union().diferencia_simetrica(beto.efectivos_union()))

    print("2. Cota de inclusión-exclusión (Proposición 2)")
    suma, union, disjuntos = cota_inclusion_exclusion([x.permisos for x in g.grupos])
    print(f"   |unión| = {union} ≤ suma = {suma}; disjuntos dos a dos: {disjuntos}")

    print("3. ana entra también a Admin-Junior")
    ana.asignar(junior)
    ver(ana)

    print("4. Cambios sobre Editor registrados como deltas")
    for c in (g.revocar("Editor", "publicar"), g.otorgar("Editor", "leer", "archivar")):
        print(f"   cambio {c.numero}: D = {c.delta}")
    print("   P(Editor) =", editor.permisos)

    print("5. Se revierte solo el cambio 1 (Proposición 4)")
    g.revertir(1)
    print("   P(Editor) =", editor.permisos)

    print("6. Máscaras de bits (Proposición 5)")
    u = Universo(["leer", "escribir", "publicar", "responder_tickets", "gestionar_usuarios", "archivar"])
    a, b = u.a_mascara(editor.permisos), u.a_mascara(soporte.permisos)
    print(f"   φ(Editor) = {a:06b}, φ(Soporte) = {b:06b}, XOR = {a ^ b:06b} -> {u.a_conjunto(a ^ b)}")


if __name__ == "__main__":
    main()
