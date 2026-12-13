# Gestor de permisos de acceso basado en teoría de conjuntos

Proyecto integrador de Matemática Discreta I, Grupo 1. Carrera de Software, FIE, ESPOCH.

El programa calcula los permisos efectivos de un usuario que pertenece a varios grupos y permite revertir cualquier cambio hecho sobre un grupo.

## Base matemática

- Cada grupo G es un conjunto P(G) ⊆ U. Los permisos efectivos son la unión (política permisiva) o la intersección (política restrictiva) de los conjuntos de sus grupos.
- Unidad 4: (P(U), △) es un grupo abeliano donde cada elemento es su propio inverso. Cada cambio se guarda como un conjunto D y se revierte calculando P(G) △ D.
- Las máscaras de bits usan el isomorfismo entre (P(U), △) y (Z₂ⁿ, ⊕).

## Instalación y ejecución

Requiere Python 3.10 o superior. El programa no usa bibliotecas externas; las pruebas usan pytest y pytest-cov.

```
pip install -r requirements-dev.txt
python src/demo_cli.py      # demostración en consola
python src/servidor.py      # interfaz web en http://127.0.0.1:8000
python src/medir.py         # mediciones de rendimiento
```

## Pruebas

```
pytest
```

Muestra la cobertura del núcleo y falla si baja del 70 %.

## Estructura

- `src/permisos/`: núcleo (`conjunto.py`, `mascara.py`, `modelo.py`)
- `src/servidor.py` y `src/web/`: interfaz web, que usa el núcleo
- `tests/`: banco de pruebas
- `docs/final/`: informe final y sus fuentes
- `docs/mediciones/`: salidas de las pruebas, la demo y las mediciones

## Integrantes

- Erick Ronaldo Alvear Alvear: líder
- Henry Daniel Sinaluisa Apiña: matemático y modelador formal
- Leonel Alejandro Valdiviezo Lluilema: desarrollador de algoritmos
- Erick Jose Toaquiza Pazuña: desarrollador full stack e interfaz
- Sandro Misael Grefa Narváez: QA y verificación
- German Josuhe Viteri Freire: documentación y DevOps

El uso de inteligencia artificial se declara en el Anexo B del informe.
