import sys, csv
from lib import *
R='D:/Downloads/Proyecto_Final_G01/'; F=R+'docs/final/fuentes/'
s=d.sections[0]; margins(s); s.different_first_page_header_footer=True
fp=s.footer.paragraphs[0]; fp.alignment=AL.CENTER; field(fp,'PAGE','1')
d.core_properties.title='Gestor de permisos de acceso basado en teoría de conjuntos'; d.core_properties.author='Grupo 1'
REPO='https://github.com/usuaeaeeas/gestor-permisos-conjuntos'
rows=[list(map(float,r)) for r in list(csv.reader(open(R+'docs/mediciones/tiempos.csv')))[1:]]
es=lambda x,n:f'{x:.{n}f}'.replace('.',',')
# ---------------- Portada
def cen(t,sz,b=False,after=4,col=None):
    p=d.add_paragraph(); p.alignment=AL.CENTER; p.paragraph_format.line_spacing=1.1; p.paragraph_format.space_after=Pt(after); r=p.add_run(t); r.bold=b; r.font.size=Pt(sz)
    if col is not None: r.font.color.rgb=col
    return p
cen('ESCUELA SUPERIOR POLITÉCNICA DE CHIMBORAZO',14,True); cen('FACULTAD DE INFORMÁTICA Y ELECTRÓNICA',12); cen('CARRERA DE SOFTWARE',12,after=10)
p=d.add_paragraph(); p.alignment=AL.CENTER; p.paragraph_format.line_spacing=1; p.add_run().add_picture(F+'logo.jpeg',width=Cm(3.2))
cen('INFORME TÉCNICO FINAL',13,True,6); cen('Gestor de permisos de acceso basado en teoría de conjuntos',19,True,8,NAVY)
cen('Proyecto integrador de Matemática Discreta I (PAO 3)',12,after=4); cen('Línea temática: Teoría de conjuntos y operaciones de conjuntos',12,after=12)
cen('Grupo 1',12,True,6)
Tab('',['Integrante','Rol','Correo institucional'],[
 ['Erick Ronaldo Alvear Alvear','Líder / Product Owner','eralvear@espoch.edu.ec'],
 ['Henry Daniel Sinaluisa Apiña','Matemático / Modelador formal','henryd.sinaluisa@espoch.edu.ec'],
 ['Leonel Alejandro Valdiviezo Lluilema','Desarrollador de algoritmos','leonel.valdiviezo@espoch.edu.ec'],
 ['Erick Jose Toaquiza Pazuña','Desarrollador full stack / UI','erick.toaquiza@espoch.edu.ec'],
 ['Sandro Misael Grefa Narváez','QA / Verificador','misael.grefa@espoch.edu.ec'],
 ['German Josuhe Viteri Freire','Documentador / DevOps','german.viteri@espoch.edu.ec']],[5.6,4.7,5.2],cap=False)
cen('Docente: Lcda. Miriam Ávila, Mg.',12); cen('Período académico: septiembre 2026 – febrero 2027',12); cen('Repositorio: '+REPO,10.5,after=14); cen('Riobamba, Ecuador. Diciembre de 2026',12)
# ---------------- Resumen
H('Resumen ejecutivo',1,True)
P('En un sistema con control de acceso basado en roles, un usuario puede pertenecer a varios grupos a la vez y cada grupo aporta sus propios permisos. El proyecto aborda dos problemas: calcular qué permisos tiene finalmente ese usuario y deshacer un cambio de permisos sin perder los que se hicieron después.')
P('El modelo representa cada grupo como un subconjunto $P(G)$ de un universo finito $U$. Los permisos efectivos se obtienen con la unión (política permisiva) o con la intersección (política restrictiva). Para los cambios se usa una estructura de la Unidad 4: $(𝒫(U), △)$ es un grupo abeliano en el que cada elemento es su propio inverso. Cada cambio se guarda como un conjunto $D$ y se revierte operando otra vez con $D$.')
P('El informe demuestra cinco proposiciones: el orden de asignación de los grupos no altera la unión, el tamaño de la unión está acotado por la suma de los tamaños, la diferencia simétrica forma un grupo abeliano, los cambios pueden revertirse en cualquier orden y las máscaras de bits son una representación isomorfa de los conjuntos de permisos.')
P('El núcleo se escribió en Python sobre una tabla hash propia, sin usar los tipos `set` ni `dict`. Incluye una demostración en consola y una interfaz web que delega todos los cálculos en ese núcleo. Las 19 pruebas automatizadas pasan y cubren el 98,76 % del núcleo. Con 8000 permisos por conjunto, la unión tarda 55,8 ms y el tiempo crece de forma lineal, como predice el análisis. También se documenta un límite: cuando dos cambios afectan al mismo permiso, revertir solo el primero modifica el efecto del segundo.')
P('**Palabras clave:** teoría de conjuntos, control de acceso basado en roles, diferencia simétrica, grupo abeliano, máscaras de bits.')
p=cen('Índice',15,True,10,NAVY); p.alignment=AL.LEFT; p.paragraph_format.page_break_before=True
field(d.add_paragraph(),'TOC \\o "1-2" \\h \\z \\u','')
# ---------------- 1
H('1. Introducción',1,True)
H('1.1 Problema y contexto',2)
P('El control de acceso basado en roles (RBAC, por sus siglas en inglés) asigna permisos a roles y roles a usuarios. Ferraiolo y Kuhn (1992) lo propusieron para organizaciones donde los permisos dependen de la función que cumple cada persona. En la práctica una persona cumple varias funciones. Un empleado puede editar contenido y, al mismo tiempo, atender tickets de soporte; entonces pertenece a dos grupos y el sistema debe decidir qué puede hacer.')
P('Esa decisión suele programarse con condicionales: si es editor puede publicar, si es de soporte puede responder tickets, y así con cada caso. El código crece con cada grupo nuevo y es difícil asegurar que dos caminos distintos den la misma respuesta. Tampoco responde preguntas generales, como si importa el orden en que se asignaron los grupos o cuándo dos grupos otorgan casi lo mismo.')
P('El segundo problema aparece al administrar los grupos. Si ayer se quitó por error el permiso de publicar y hoy se agregó el de archivar, restaurar una copia anterior corrige el error pero borra el cambio de hoy. Se necesita revertir un cambio concreto del historial y conservar los demás.')
P('De aquí sale la pregunta que guía el proyecto: **¿cómo puede un sistema calcular los permisos efectivos de un usuario con varios roles, y revertir cambios en esos roles, de modo que la corrección de ambos procesos se pueda demostrar con teoría de conjuntos?** Las secciones 2.3 a 2.7 la responden en el modelo, y las secciones 5 y 6, en el programa.')
H('1.2 Justificación',2)
P('Los dos problemas tienen una formulación directa en matemática discreta. Un grupo de permisos es un conjunto finito y combinar grupos es operar con conjuntos, de modo que las preguntas anteriores se convierten en propiedades demostrables. La reversión necesita algo más: una operación que tenga inversos. La unión no los tiene, porque después de calcular $A∪B$ no se puede recuperar $A$ conociendo solo $B$. La diferencia simétrica sí los tiene, y por eso la Unidad 4 entra en el proyecto como parte de la solución.')
H('1.3 Objetivos',2)
P('**Objetivo general.** Diseñar e implementar un gestor de permisos de acceso cuyo núcleo algorítmico esté formalizado con operaciones de teoría de conjuntos, con la corrección del modelo demostrada y la implementación validada mediante pruebas automatizadas.')
P('**Objetivos específicos.** Los cuatro primeros provienen del anteproyecto. El quinto se agregó para cumplir la integración de la Unidad 4.',keep=True)
L(['Formalizar los conceptos de conjunto de permisos, política permisiva, política restrictiva y revocación con la notación de la teoría de conjuntos.',
'Demostrar que la unión de permisos es conmutativa y asociativa, y que el tamaño de los permisos efectivos está acotado según el principio de inclusión-exclusión.',
'Implementar en Python un motor de permisos que traduzca cada operación de conjuntos sin delegar el núcleo en bibliotecas externas.',
'Validar la implementación con un banco de pruebas automatizadas que cubra las proposiciones y los casos de uso, con una cobertura mínima del 70 %.',
'Integrar la estructura de grupo abeliano de $(𝒫(U), △)$ para registrar y revertir cambios de permisos.'],True)
P('El cumplimiento de cada uno se contrasta en la sección 7.')
H('1.4 Alcance y limitaciones',2)
P('El sistema crea grupos, asigna usuarios, calcula permisos efectivos con las dos políticas, compara usuarios y registra cambios reversibles. Se puede usar desde la consola o desde una interfaz web local.')
P('Quedan fuera la autenticación, la persistencia en base de datos y la jerarquía entre roles. Los datos viven en memoria y se pierden al cerrar el programa. El modelo tampoco contempla permisos negativos, es decir, una regla que prohíba algo aunque otro grupo lo permita. El historial registra cambios en los permisos de un grupo, no en la pertenencia de los usuarios.')
# ---------------- 2
H('2. Marco matemático discreto',1,True)
H('2.1 Notación y definiciones',2)
P('La Tabla 1 resume la notación del informe. Se escribe $𝒫(U)$ para el conjunto potencia y $P(G)$ para los permisos de un grupo; son objetos distintos aunque usen la misma letra.')
Tab('Notación utilizada',['Símbolo','Significado'],[
['$U$, $n=|U|$','Universo finito de permisos y su cantidad de elementos'],
['$𝒫(U)$','Conjunto de todos los subconjuntos de $U$; tiene $2^n$ elementos'],
['$P(G)$','Conjunto de permisos que otorga el grupo $G$'],
['$E_∪(u)$, $E_∩(u)$','Permisos efectivos del usuario $u$ con política permisiva y restrictiva'],
['$A△B$','Diferencia simétrica de $A$ y $B$'],
['$χ_A$','Función característica de $A$'],
['$ℤ_2^n$, $⊕$','Cadenas de $n$ bits y suma bit a bit módulo 2 (XOR)'],
['$φ$','Función que asigna a cada subconjunto su máscara de bits']],[4,11])
Def('**Definición 1 (universo de permisos).** $U=\\{u_0,u_1,…,u_{n-1}\\}$ es el conjunto finito de todos los permisos que el sistema puede otorgar, con un orden fijo de sus elementos.')
Def('**Definición 2 (permisos de un grupo).** A cada grupo $G$ se le asocia un conjunto $P(G)⊆U$.')
Def('**Definición 3 (pertenencia).** A cada usuario $u$ se le asocia una colección finita de grupos $G(u)=\\{G_1,…,G_k\\}$, con $k≥0$.')
P('El anteproyecto exigía que $G(u)$ no fuera vacío. Se corrigió porque un usuario recién creado todavía no tiene grupos y el programa debe responder también en ese caso.')
Def('**Definición 4 (operaciones).** Para $A,B⊆U$ se definen:')
E('A∪B=\\{x∈U:x∈A∨x∈B\\}'); E('A∩B=\\{x∈U:x∈A∧x∈B\\}'); E('A−B=\\{x∈U:x∈A∧x∉B\\}'); E('A△B=(A−B)∪(B−A)')
Def('**Definición 5 (permisos efectivos).** Si $G(u)=\\{G_1,…,G_k\\}$ con $k≥1$, entonces')
E('E_∪(u)=\\U_{i=1}^{k}{P(G_i)},    E_∩(u)=\\I_{i=1}^{k}{P(G_i)}')
P('Si $k=0$, se fija $E_∪(u)=E_∩(u)=∅$.')
P('El caso $k=0$ necesita una decisión explícita. La intersección de una familia vacía de subconjuntos de $U$ es, por convención, el propio $U$: la condición «pertenece a todos» se cumple por vacuidad. Aplicada a permisos, esa convención daría acceso total a quien no pertenece a ningún grupo. Por seguridad se define como vacía.')
Def('**Definición 6 (revocación y comparación).** Revocar un conjunto de permisos $R$ de un grupo $G$ es reemplazar $P(G)$ por $P(G)−R$. Comparar dos usuarios $u_1$ y $u_2$ es calcular $E_∪(u_1)△E_∪(u_2)$, que contiene los permisos en que difieren.')
Def('**Definición 7 (función característica).** Para $A⊆U$, $χ_A:U→\\{0,1\\}$ vale $χ_A(x)=1$ si $x∈A$ y $χ_A(x)=0$ si $x∉A$. Dos subconjuntos son iguales si y solo si tienen la misma función característica.')
Def('**Definición 8 (grupo abeliano).** Un par $(S,∗)$ es un grupo abeliano si la operación $∗$ es cerrada en $S$, asociativa y conmutativa, existe un neutro $e∈S$ y para cada $a∈S$ existe un inverso $b∈S$ con $a∗b=e$ (Gallian, 2021).')
Def('**Definición 9 (cambio e historial).** Un cambio que lleva los permisos de un grupo de $A$ a $B$ se representa con $D=A△B$. Un historial de $m$ cambios sobre un estado inicial $S_0$ es la sucesión $S_i=S_{i-1}△D_i$, para $1≤i≤m$.')
Def('**Definición 10 (máscara de bits).** $φ:𝒫(U)→ℤ_2^n$ asigna a $A$ la cadena cuyo bit $i$ es $χ_A(u_i)$. Escrita como número entero, la cadena es')
E('φ(A)=\\sum_{i=0}^{n-1}{χ_A(u_i)2^i}')
H('2.2 Propiedades invocadas',2)
P('Las demostraciones usan resultados conocidos que no se vuelven a probar. La Tabla 2 indica cada uno con su fuente.')
Tab('Propiedades usadas y su fuente',['Propiedad','Dónde se usa','Fuente'],[
['Conmutatividad y asociatividad de la disyunción','Proposición 1','Rosen (2019)'],
['Extensionalidad: $A=B$ si y solo si tienen los mismos elementos','Todas las igualdades de conjuntos','Halmos (1974)'],
['$|A∪B|=|A|+|B|−|A∩B|$ para conjuntos finitos','Proposición 2','Grimaldi (2004); Rosen (2019)'],
['Principio de inducción matemática','Proposiciones 2 y 4, Corolario 1','Epp (2020)'],
['La suma en $ℤ_2$ es asociativa y conmutativa','Proposiciones 3 y 5','Gallian (2021)'],
['Unicidad de la representación binaria de un entero','Proposición 5','Rosen (2019)'],
['Búsqueda en tabla hash en tiempo esperado $O(1)$','Análisis de complejidad','Cormen et al. (2022)']],[7.2,4.3,4])
H('2.3 Proposición 1: el orden de los grupos no importa',2)
Def('**Proposición 1.** Para todo $A,B,C⊆U$ se cumple $A∪B=B∪A$ y $(A∪B)∪C=A∪(B∪C)$.')
P('**Demostración.** Sea $x∈U$. Por la definición de unión, $x∈A∪B$ equivale a $x∈A∨x∈B$. La disyunción es conmutativa, así que equivale a $x∈B∨x∈A$, es decir, a $x∈B∪A$. Como $x$ es arbitrario, $A∪B=B∪A$ por extensionalidad.')
P('Para la asociatividad, $x∈(A∪B)∪C$ equivale a $(x∈A∨x∈B)∨x∈C$. Por la asociatividad de la disyunción equivale a $x∈A∨(x∈B∨x∈C)$, que es $x∈A∪(B∪C)$. ∎')
P('El programa no calcula una unión de $k$ conjuntos de una sola vez. Parte de $W_0=∅$ y repite $W_i=W_{i-1}∪P(G_i)$. El corolario siguiente garantiza que ese ciclo calcula lo que pide la Definición 5.')
Def('**Corolario 1 (corrección del ciclo).** Para todo $i≥0$, $W_i=\\{x∈U:∃j (1≤j≤i∧x∈P(G_j))\\}$. En particular, $W_k=E_∪(u)$ y el resultado no depende del orden de los grupos.')
P('**Demostración.** Por inducción sobre $i$. Si $i=0$, no existe ningún $j$ con $1≤j≤0$, el conjunto de la derecha es vacío y coincide con $W_0$. Supóngase cierto para $i$. Entonces $x∈W_{i+1}$ equivale a $x∈W_i∨x∈P(G_{i+1})$. Por la hipótesis, esto significa que $x∈P(G_j)$ para algún $j≤i$ o bien $x∈P(G_{i+1})$, o sea, para algún $j≤i+1$. La condición final «existe un grupo que otorga $x$» no menciona el orden, por lo que cualquier reordenamiento da el mismo conjunto. ∎')
H('2.4 Proposición 2: cota del tamaño de la unión',2)
Def('**Proposición 2.** Sean $A_1,…,A_k$ conjuntos finitos, con $k≥1$. Entonces')
E('|\\U_{i=1}^{k}{A_i}|≤\\sum_{i=1}^{k}{|A_i|}')
P('y la igualdad se cumple si y solo si los conjuntos son disjuntos dos a dos.')
P('El anteproyecto probaba la desigualdad para todo $k$, pero la condición de igualdad solo para dos conjuntos. Aquí se demuestran las dos partes en la misma inducción.')
P('**Demostración.** Por inducción sobre $k$.')
P('*Caso base.* Si $k=1$, ambos lados valen $|A_1|$. No hay pares que comparar, así que la condición de ser disjuntos dos a dos se cumple por vacuidad.')
P('*Paso inductivo.* Supóngase que la proposición vale para $k$ conjuntos y sea $W=A_1∪…∪A_k$. Por inclusión-exclusión para dos conjuntos,')
E('|W∪A_{k+1}|=|W|+|A_{k+1}|−|W∩A_{k+1}|')
P('Como $|W∩A_{k+1}|≥0$ y, por hipótesis, $|W|≤|A_1|+…+|A_k|$, resulta')
E('|W∪A_{k+1}|≤|W|+|A_{k+1}|≤\\sum_{i=1}^{k+1}{|A_i|}')
P('La igualdad entre los extremos exige que las dos desigualdades sean igualdades. La segunda lo es si y solo si $|W|=|A_1|+…+|A_k|$, lo que por hipótesis equivale a que $A_1,…,A_k$ sean disjuntos dos a dos. La primera lo es si y solo si $W∩A_{k+1}=∅$. Por distributividad, $W∩A_{k+1}$ es la unión de los conjuntos $A_i∩A_{k+1}$ con $i≤k$, y una unión es vacía solo cuando todos sus términos lo son. Las dos condiciones juntas dicen que $A_1,…,A_{k+1}$ son disjuntos dos a dos. ∎')
P('La diferencia entre la suma y el tamaño de la unión cuenta las repeticiones: cada permiso otorgado por $r$ grupos aporta $r−1$. Sirve para detectar roles redundantes.')
H('2.5 Integración de la Unidad 4: el grupo de los cambios',2)
P('La vía de integración es la que sugiere el instructivo para la línea de conjuntos: $(𝒫(U),△)$ como grupo abeliano, usado para revertir cambios de permisos.')
Def('**Lema 1.** Para todo $A,B⊆U$ y todo $x∈U$, $χ_{A△B}(x)≡χ_A(x)+χ_B(x)$ (mód 2).')
P('**Demostración.** Hay cuatro casos. Si $x$ está en ambos conjuntos, no pertenece ni a $A−B$ ni a $B−A$, luego $χ_{A△B}(x)=0$, y $1+1≡0$. Si no está en ninguno, ambos lados valen 0. Si está solo en $A$, pertenece a $A−B$, luego $χ_{A△B}(x)=1=1+0$. El caso en que está solo en $B$ es simétrico. ∎')
Def('**Proposición 3.** $(𝒫(U),△)$ es un grupo abeliano con neutro $∅$, y cada $A∈𝒫(U)$ es su propio inverso.')
P('**Demostración.** Se verifica cada condición de la Definición 8.',keep=True)
L(['*Cerradura.* Si $A,B⊆U$, entonces $A−B⊆U$ y $B−A⊆U$, de modo que $A△B⊆U$.',
'*Asociatividad.* Por el Lema 1 aplicado dos veces, la función característica de $(A△B)△C$ en $x$ es congruente con $(χ_A(x)+χ_B(x))+χ_C(x)$ módulo 2, y la de $A△(B△C)$ con $χ_A(x)+(χ_B(x)+χ_C(x))$. La suma en $ℤ_2$ es asociativa, así que ambas funciones coinciden y los conjuntos son iguales.',
'*Conmutatividad.* $χ_A(x)+χ_B(x)=χ_B(x)+χ_A(x)$, luego $A△B=B△A$.',
'*Neutro.* $A△∅=(A−∅)∪(∅−A)=A∪∅=A$.',
'*Inverso.* $A△A=(A−A)∪(A−A)=∅$. ∎'])
P('La Tabla 3 muestra la operación para $U=\\{a,b\\}$. Cada elemento aparece una vez en cada fila y en cada columna, y la diagonal es siempre $∅$ porque cada conjunto es su propio inverso.')
Tab('Tabla de Cayley de $(𝒫(\\{a,b\\}),△)$',['$△$','$∅$','$\\{a\\}$','$\\{b\\}$','$\\{a,b\\}$'],[
['$∅$','$∅$','$\\{a\\}$','$\\{b\\}$','$\\{a,b\\}$'],['$\\{a\\}$','$\\{a\\}$','$∅$','$\\{a,b\\}$','$\\{b\\}$'],['$\\{b\\}$','$\\{b\\}$','$\\{a,b\\}$','$∅$','$\\{a\\}$'],['$\\{a,b\\}$','$\\{a,b\\}$','$\\{b\\}$','$\\{a\\}$','$∅$']],[2.2]*5)
Def('**Corolario 2 (cálculo del cambio).** Dados $A,B⊆U$, la ecuación $A△X=B$ tiene solución única $X=A△B$.')
P('**Demostración.** Operando ambos lados con $A$ se obtiene $A△(A△X)=A△B$. Por asociatividad e inverso, el lado izquierdo es $∅△X=X$. Ese valor cumple la ecuación, porque $A△(A△B)=B$. ∎')
P('El corolario justifica la Definición 9: entre dos estados hay un solo cambio posible y se calcula con la misma operación.')
Def('**Observación 1.** $(𝒫(U),∪)$ no es un grupo cuando $U≠∅$.')
P('El neutro sería $∅$. Si $A≠∅$, ningún $B$ cumple $A∪B=∅$, porque $A⊆A∪B$. La unión sirve para combinar grupos, pero no para deshacer cambios.')
H('2.6 Proposición 4: reversión de cambios',2)
Def('**Proposición 4.** Sea $S_0,S_1,…,S_m$ un historial con cambios $D_1,…,D_m$. Entonces: (a) $S_m=S_0△D_1△…△D_m$; (b) para cada $j$, $S_m△D_j$ es el estado que se obtiene al aplicar sobre $S_0$ todos los cambios excepto $D_j$; (c) al operar $S_m$ con todos los $D_j$, en cualquier orden, se recupera $S_0$.')
P('**Demostración.** (a) Por inducción sobre $m$. Si $m=0$ no hay cambios y la igualdad es $S_0=S_0$. Si vale para $m$, entonces $S_{m+1}=S_m△D_{m+1}=(S_0△D_1△…△D_m)△D_{m+1}$, que es la igualdad para $m+1$.')
P('(b) Por (a), $S_m△D_j=S_0△D_1△…△D_m△D_j$. La Proposición 3 permite reordenar los términos hasta que las dos apariciones de $D_j$ queden juntas. Como $D_j△D_j=∅$ y $∅$ es el neutro, ambas desaparecen y quedan los demás cambios.')
P('(c) Se aplica (b) una vez por cada cambio. Cada paso elimina un $D_j$ distinto sin alterar los restantes, y tras $m$ pasos solo queda $S_0$. Como (b) vale para cualquier $j$, el orden es libre. ∎')
P('La parte (b) tiene una lectura que conviene precisar. Lo que se conserva son los demás conjuntos $D_i$, no necesariamente la intención con que se hicieron.')
Def('**Observación 2 (cambios sin solapamiento).** Si $D_j∩D_i=∅$ para todo $i>j$, revertir $D_j$ devuelve los permisos de $D_j$ al estado que tenían antes del cambio $j$ y deja iguales todos los demás.')
P('En efecto, si $x∈D_j$, ningún cambio posterior lo tocó, así que su situación en $S_m$ es la de $S_j$; al operar con $D_j$ vuelve a la de $S_{j-1}$. Si $x∉D_j$, operar con $D_j$ no lo afecta.')
Def('**Observación 3 (cambios solapados).** Si un cambio posterior tocó el mismo permiso, revertir $D_j$ invierte el estado actual de ese permiso, que no siempre vuelve al que tenía en $S_{j-1}$.')
P('Por ejemplo, sea $S_0=\\{\\t{leer},\\t{publicar}\\}$. Se revoca publicar, con $D_1=\\{\\t{publicar}\\}$, y después se vuelve a otorgar, con $D_2=\\{\\t{publicar}\\}$. Al revertir solo $D_1$ queda $S_0△D_2=\\{\\t{leer}\\}$: el permiso desaparece aunque el último cambio lo había otorgado. El álgebra es correcta, pero el resultado puede sorprender a quien administra el sistema. La sección 6.4 analiza esta consecuencia.')
H('2.7 Proposición 5: las máscaras de bits representan el modelo',2)
Def('**Proposición 5.** $φ$ es un isomorfismo de $(𝒫(U),△)$ en $(ℤ_2^n,⊕)$.')
P('**Demostración.** *Homomorfismo.* El bit $i$ de $φ(A△B)$ es $χ_{A△B}(u_i)$. Por el Lema 1 es igual a $χ_A(u_i)+χ_B(u_i)$ módulo 2, que es el bit $i$ de $φ(A)⊕φ(B)$. Como coinciden en todos los bits, $φ(A△B)=φ(A)⊕φ(B)$.')
P('*Inyectividad.* Si $φ(A)=φ(B)$, entonces $χ_A(u_i)=χ_B(u_i)$ para todo $i$, y por tanto $A=B$.')
P('*Sobreyectividad.* Dada una cadena $b_0,…,b_{n-1}$, el conjunto $\\{u_i:b_i=1\\}$ tiene esa cadena como imagen. ∎')
P('La unicidad de la representación binaria permite guardar la cadena como un entero entre 0 y $2^n−1$ sin ambigüedad. Con el mismo razonamiento bit a bit, la unión corresponde al OR y la intersección al AND. La Figura 1 muestra dos grupos de ejemplo. Con el orden leer, escribir, publicar, responder_tickets, y con el bit 0 a la derecha, sus máscaras son $φ(A)=0111$ y $φ(B)=1001$. Su XOR, $1110$, representa las dos regiones exteriores.')
Fig(F+'venn.png',9.5,'Permisos de los grupos Editor y Soporte. La diferencia simétrica está formada por las regiones no compartidas')
H('2.8 Trabajos relacionados',2)
P('La Tabla 4 compara tres trabajos sobre RBAC con este proyecto.')
Tab('Trabajos relacionados y diferencias con este proyecto',['Trabajo','Aporte','Diferencia con este proyecto'],[
['Ferraiolo y Kuhn (1992)','Presentan RBAC como alternativa al control de acceso discrecional para organizaciones civiles y comerciales.','Trata la autorización. Este proyecto agrega el problema de revertir cambios y le da una estructura algebraica.'],
['Sandhu et al. (1996)','Definen una familia de modelos que agrega jerarquías de roles y restricciones al modelo básico.','Su modelo es más amplio. Aquí se toma solo el caso básico y se demuestran las propiedades de la combinación de grupos.'],
['Ferraiolo et al. (2001)','Proponen un estándar con un modelo de referencia y una especificación funcional administrativa.','Especifica un sistema RBAC completo. Este proyecto expresa los cambios de permisos como elementos de un grupo abeliano, lo que permite revertirlos en cualquier orden.']],[3.3,6.1,6.1])
P('El proyecto no propone un modelo nuevo de control de acceso. Toma la asignación de varios roles por usuario, que ya está en esos trabajos, demuestra las propiedades que el programa necesita y agrega el historial reversible.')
# ---------------- 3
H('3. Diseño de la solución',1,True)
H('3.1 Arquitectura',2)
P('La Figura 2 muestra los módulos. El núcleo no conoce la consola, el navegador ni el formato JSON; por eso puede probarse solo. La interfaz web pide cada resultado al servidor local, que lo calcula con el núcleo. Así, los cálculos que se ven en pantalla son los mismos que verifican las pruebas.')
Fig(F+'arq.png',13.2,'Arquitectura del sistema. Las flechas indican qué módulo usa a cuál')
H('3.2 Estructuras de datos',2)
P('El modelo pide tres cosas a la estructura que represente un conjunto: que no repita elementos, que su orden no influya y que responda rápido a la pregunta $x∈A$, de la que dependen todas las operaciones de la Definición 4. Una lista obliga a recorrer todos los elementos en cada consulta. Una tabla hash responde en tiempo esperado constante (Cormen et al., 2022). La Tabla 5 resume las decisiones.')
Tab('Estructuras de datos y su justificación',['Estructura','Representa','Justificación'],[
['Tabla hash con encadenamiento (`ConjuntoPermisos`)','$A⊆U$','Pertenencia en $O(1)$ esperado; descarta repetidos al insertar'],
['Lista sin repetidos (`Universo`)','$U=\\{u_0,…,u_{n-1}\\}$','La máscara necesita una posición fija para cada permiso'],
['Entero','$φ(A)∈ℤ_2^n$','Una operación de bits procesa muchos permisos a la vez'],
['Lista de cambios (`historial`)','$D_1,…,D_m$','Conserva cada $D_i$ para volver a operarlo (Proposición 4)']],[5.2,3.6,6.7])
P('La tabla usa una función hash polinomial. Si $s_1,…,s_q$ son los octetos del nombre del permiso,',keep=True)
E('h(s)=(\\sum_{i=1}^{q}{s_ib^{q-i}}) \\t{mód} p')
P('con $b=131$ y $p=2^{31}−1$, que es primo. Se evalúa con la regla de Horner. Cuando la cantidad de elementos supera el 75 % de las cubetas, la tabla duplica su tamaño.')
H('3.3 Algoritmos',2)
P('Los algoritmos 1 a 3 son la base del núcleo. El primero calcula los permisos efectivos con la política permisiva y su corrección es el Corolario 1.',keep=True)
Code('''Algoritmo 1. EfectivosUnion(u)
  W ← ∅
  para cada grupo G en G(u) hacer
      W ← W ∪ P(G)          // invariante: W reúne los grupos ya recorridos
  devolver W''',9.5)
P('El segundo aplica la definición de diferencia simétrica con una búsqueda por elemento.',keep=True)
Code('''Algoritmo 2. DiferenciaSimetrica(A, B)
  R ← ∅
  para cada x en A: si x ∉ B, insertar x en R      // A − B
  para cada x en B: si x ∉ A, insertar x en R      // B − A
  devolver R''',9.5)
P('El tercero registra un cambio y lo revierte. El conjunto $D$ se calcula con el Corolario 2 a partir del estado real del grupo. Esto importa cuando se otorga un permiso que el grupo ya tenía: el cambio es $∅$, y revertirlo no quita nada.',keep=True)
Code('''Algoritmo 3a. Fijar(G, B)
  D ← P(G) △ B
  P(G) ← P(G) △ D
  agregar (G, D) al historial

Algoritmo 3b. Revertir(j)
  si el cambio j no existe o ya fue revertido: error
  P(G_j) ← P(G_j) △ D_j
  marcar el cambio j como revertido''',9.5)
P('Otorgar un conjunto $R$ es `Fijar` con $B=P(G)∪R$, y revocarlo es `Fijar` con $B=P(G)−R$.')
H('3.4 Complejidad',2)
P('La Tabla 6 presenta el costo esperado de cada operación. Se supone que la función hash reparte bien las claves y que la longitud de los nombres está acotada por una constante.')
Tab('Complejidad esperada',['Operación','Tiempo','Espacio extra','Argumento'],[
['$x∈A$','$O(1)$','$O(1)$','Con factor de carga menor o igual a 0,75, la cubeta tiene longitud esperada constante'],
['Insertar','$O(1)$ amortizado','$O(1)$ amortizado','Duplicar la tabla cuesta $O(|A|)$, pero ocurre tras una cantidad proporcional de inserciones'],
['$A∪B$','$Θ(|A|+|B|)$','$O(|A|+|B|)$','Se copia $A$ y se insertan los elementos de $B$'],
['$A∩B$','$O(\\t{mín}(|A|,|B|))$','$O(\\t{mín}(|A|,|B|))$','Se recorre el menor y se consulta en el mayor'],
['$A−B$','$O(|A|)$','$O(|A|)$','Una consulta en $B$ por cada elemento de $A$'],
['$A△B$','$Θ(|A|+|B|)$','$O(|A|+|B|)$','Dos diferencias y una unión'],
['$E_∪(u)$, $k$ grupos','$O(k|U|)$','$O(|U|)$','Cada una de las $k$ uniones maneja a lo sumo $2|U|$ elementos'],
['Revertir','$O(|P(G)|+|D|)$','$O(|P(G)|+|D|)$','Una diferencia simétrica'],
['$φ(A)$','$O(|U|)$ consultas','$O(|U|)$ bits','Una consulta por cada permiso del universo']],[2.7,3.3,3.3,6.2],9.5)
P('El tiempo de $E_∪(u)$ corrige el borrador anterior, que lo daba como $O(k·m)$ para $k$ grupos de tamaño $m$. El algoritmo copia el acumulado en cada vuelta. Si los grupos son disjuntos, el acumulado crece y las copias suman $m+2m+…+km$, que es $Θ(k^2m)$. La cota $O(k|U|)$ es coherente con eso, porque en ese caso $|U|≥km$.')
P('En el peor caso, si todas las claves cayeran en la misma cubeta, cada consulta costaría $O(|A|)$ y la unión sería cuadrática. La sección 4.4 relata un defecto real en el reparto de las claves.')
H('3.5 Correspondencia entre formalismo y software',2)
P('La Tabla 7 relaciona cada elemento del modelo con el código que lo implementa y la prueba que lo comprueba. Las pruebas están en `tests/test_permisos.py`.')
Tab('Correspondencia formalismo–software',['Elemento formal','Código','Prueba'],[
['Definición 2, $P(G)⊆U$','`ConjuntoPermisos`, `Grupo`','`test_borde_colisiones_y_redimension`'],
['Definición 4, operaciones','`union`, `interseccion`, `diferencia`, `diferencia_simetrica`','`test_operaciones_segun_definicion`'],
['Definición 5, $E_∪$ y $E_∩$','`efectivos_union`, `efectivos_interseccion`','`test_ejemplo_minimo_calculado_a_mano`, `test_borde_usuario_sin_grupos_y_con_un_grupo`'],
['Proposición 1 y Corolario 1','ciclo de `efectivos_union`','`test_prop1_union_conmutativa_y_asociativa`, `test_prop1_orden_de_asignacion_irrelevante`'],
['Proposición 2','`cota_inclusion_exclusion`','`test_prop2_cota_e_igualdad_solo_si_disjuntos`'],
['Proposición 3','`diferencia_simetrica`','`test_prop3_grupo_abeliano`'],
['Observación 1','`union`','`test_la_union_no_admite_inversos`'],
['Corolario 2 y Definición 9','`Gestor.fijar_permisos`','`test_otorgar_un_permiso_existente_no_genera_delta`'],
['Proposición 4','`Gestor.revertir`','`test_prop4_revertir_en_cualquier_orden`, `test_prop4_revertir_un_cambio_intermedio_conserva_los_demas`'],
['Observación 3','`Gestor.revertir`','`test_prop4_limite_cambios_solapados`'],
['Proposición 5','`Universo.a_mascara`, `a_conjunto`','`test_prop5_isomorfismo_con_z2n`']],[3.2,4.3,8],9.5)
# ---------------- 4
H('4. Implementación',1,True)
P('El programa está escrito en Python 3 y fue probado con la versión 3.14. No usa bibliotecas externas: el servidor emplea el módulo `http.server` de la biblioteca estándar. Las pruebas usan pytest (pytest-dev, s. f.) y pytest-cov, y las gráficas de este informe se hicieron con matplotlib.')
H('4.1 Módulo conjunto.py',2)
P('Contiene la clase `ConjuntoPermisos`. El borrador anterior llamaba «tabla hash propia» a un diccionario de Python y comparaba conjuntos con `set`. Se reescribió para que el núcleo no dependa de esos tipos. Las cubetas son listas, y la inserción revisa la cubeta para no repetir elementos:',keep=True)
Code('''def hash_polinomial(texto: str) -> int:
    """h(s) = (s1*b^(m-1) + ... + sm) mod p, evaluado con la regla de Horner."""
    h = 0
    for octeto in texto.encode("utf-8"):
        h = (h * BASE + octeto) % PRIMO
    return h

def agregar(self, permiso: str) -> None:
    cubeta = self._cubeta(permiso)
    if permiso in cubeta:          # un conjunto no repite elementos
        return
    cubeta.append(permiso)
    self._n += 1
    if self._n > CARGA_MAXIMA * len(self._cubetas):
        self._redimensionar()''')
P('Las operaciones siguen la Definición 4. La condición de cada comprensión es el predicado que aparece en la definición:',keep=True)
Code('''def interseccion(self, otro):
    """A ∩ B = {x | x ∈ A ∧ x ∈ B}."""
    menor, mayor = (self, otro) if len(self) <= len(otro) else (otro, self)
    return ConjuntoPermisos(x for x in menor if x in mayor)

def diferencia(self, otro):
    """A − B = {x | x ∈ A ∧ x ∉ B}."""
    return ConjuntoPermisos(x for x in self if x not in otro)

def diferencia_simetrica(self, otro):
    """A △ B = (A − B) ∪ (B − A)."""
    return self.diferencia(otro).union(otro.diferencia(self))''')
P('La igualdad comprueba que $|A|=|B|$ y que $A⊆B$. Para conjuntos finitos es suficiente: si $A⊆B$ y $A≠B$, habría un elemento en $B−A$ y entonces $|A|<|B|$.')
H('4.2 Módulo modelo.py',2)
P('Define `Grupo`, `Usuario` y `Gestor`. Este último lleva la Unidad 4 al código. El método `fijar_permisos` calcula $D=P(G)△B$ según el Corolario 2, y `revertir` aplica la Proposición 4:',keep=True)
Code('''def fijar_permisos(self, nombre, nuevos):
    grupo = self.grupo(nombre)
    delta = grupo.permisos.diferencia_simetrica(nuevos)          # Corolario 2
    grupo.permisos = grupo.permisos.diferencia_simetrica(delta)  # Definición 9
    cambio = Cambio(len(self.historial) + 1, nombre, delta)
    self.historial.append(cambio)
    return cambio

def revertir(self, numero):
    # ... se valida que el cambio exista y no esté revertido
    grupo = self.grupo(cambio.grupo)
    grupo.permisos = grupo.permisos.diferencia_simetrica(cambio.delta)
    cambio.revertido = True                                      # D △ D = ∅''')
P('El método `revertir` no necesita saber si el cambio original otorgó o quitó permisos. Tampoco guarda copias de los estados anteriores.')
H('4.3 Módulo mascara.py e interfaces',2)
P('La clase `Universo` fija el orden de los permisos e implementa $φ$ y $φ^{−1}$. Si un conjunto contiene un permiso que no está en $U$, `a_mascara` produce un error, porque $φ$ no está definida para él:',keep=True)
Code('''def a_mascara(self, a):
    mascara = encontrados = 0
    for i, p in enumerate(self.permisos):
        if p in a:
            mascara |= 1 << i          # el bit i es la función característica
            encontrados += 1
    if encontrados != len(a):
        raise ValueError("el conjunto contiene permisos que no están en U")
    return mascara''')
P('La interfaz web, en la Figura 3, muestra los grupos, el diagrama de Venn, los permisos efectivos, la cota de la Proposición 2 y el historial con un botón para revertir cada cambio. El servidor ofrece dos rutas: `/api/calcular` devuelve los permisos efectivos y los datos de la cota, y `/api/delta` calcula $P(G)△D$. La misma ruta aplica un cambio y lo revierte. La lista de cambios de la página se guarda en el navegador.')
Fig(F+'web.png',10.2,'Interfaz web después de revocar publicar, otorgar archivar y revertir solo el primer cambio')
H('4.4 Decisiones de ingeniería y dificultades',2)
P('**La función hash agrupaba las claves.** La primera versión usaba la base 257. Todas las pruebas pasaban, pero al medir el rendimiento una cubeta llegó a tener 30 elementos. Con 8000 claves de la forma `permiso_i`, 15 278 de las 16 384 cubetas quedaban vacías. La base $257=2^8+1$ resultó una mala elección para una tabla cuya cantidad de cubetas es potencia de 2, porque es congruente con 1 módulo 256 y mezcla poco los bits bajos, que son los que eligen la cubeta. Con la base 131 la cubeta más larga bajó a 4 elementos con los mismos datos. Se agregó la prueba `test_hash_reparte_las_claves` para que el defecto no vuelva.')
P('**La interfaz calculaba por su cuenta.** La versión anterior repetía la unión y la intersección en JavaScript con el tipo `Set` del navegador. Lo que se veía en pantalla no era el código verificado. Se quitaron esos cálculos y ahora la página consulta al núcleo.')
P('**Registrar lo pedido o lo ocurrido.** Si al otorgar leer a un grupo que ya lo tiene se guardara $D=\\{\\t{leer}\\}$, aplicar ese cambio quitaría el permiso. Por eso $D$ se calcula siempre comparando el estado actual con el deseado.')
P('**Objetos mutables.** `ConjuntoPermisos` se puede modificar, así que se desactivó su método `__hash__`. Las operaciones devuelven conjuntos nuevos y no alteran sus operandos; por eso los cambios guardados en el historial no se modifican al operar con ellos.')
H('4.5 Metodología de trabajo',2)
P('El trabajo se desarrolló en tres etapas.',keep=True)
L(['**Anteproyecto (octubre de 2026).** Registro del tema, primera versión del motor con sus pruebas y documento de la Fase I, entregado el 30 de octubre y calificado el 4 de noviembre.',
'**Desarrollo final (diciembre de 2026).** Reescritura del núcleo, integración de la Unidad 4, banco de pruebas, mediciones e informe.',
'**Integración en el repositorio (desde el 13 de diciembre de 2026).** Cada módulo se sube en una rama `feature/*` y entra a `main` con un pull request. El orden sigue las dependencias: núcleo, máscaras, interfaz, pruebas y documentación.'],True)
P('[COMPLETAR: número de sprints realizados, duración y fechas de cada uno; si no se trabajó con sprints, decirlo aquí.] [COMPLETAR: fechas del Sprint Review, de la entrega final y de la defensa, que en el anteproyecto quedaron por confirmar.]')
P('La evidencia del trabajo colaborativo son los commits, las ramas y los pull requests del repositorio, que se muestran en el Anexo E.')
P('**Uso de inteligencia artificial.** Se usó Claude Code (Anthropic) para redactar el informe y generar parte del código, las pruebas y las demostraciones. El Anexo B detalla cada uso y su verificación.')
# ---------------- 5
H('5. Verificación y pruebas',1,True)
H('5.1 Estrategia',2)
P('El banco se ejecuta con un solo comando, `pytest`, desde la raíz del repositorio. Combina cuatro tipos de prueba: el ejemplo resuelto a mano, la comprobación de cada proposición, los casos de borde y los casos de uso.')
P('Para las proposiciones se aprovechó que el universo puede ser pequeño. Con $|U|=4$ hay $2^4=16$ subconjuntos, 256 pares y 4096 ternas, y las pruebas los recorren todos. Este procedimiento no reemplaza a la demostración, que vale para cualquier $n$. Comprueba algo distinto: que el código cumple la propiedad en todos los casos de ese tamaño, sin depender de ejemplos elegidos por quien programa. Probar todas las entradas de un programa suele ser imposible (Myers et al., 2011); aquí es viable porque el dominio se restringe a un universo pequeño.')
H('5.2 Ejemplo mínimo resuelto a mano',2)
P('El anteproyecto planteaba el caso de una persona que es editora y miembro de soporte, pero no lo resolvía paso a paso. Se desarrolla aquí y es la primera prueba del banco. La usuaria ana pertenece a Editor y a Soporte, con estos permisos:',keep=True)
E('A=P(\\t{Editor})=\\{\\t{leer},\\t{escribir},\\t{publicar}\\}')
E('B=P(\\t{Soporte})=\\{\\t{leer},\\t{responder_tickets}\\}')
L(['Unión: se reúnen los elementos de ambos y leer se escribe una sola vez. El resultado es $E_∪(\\t{ana})$ = {leer, escribir, publicar, responder_tickets}, con 4 elementos.',
'Intersección: el único elemento común es leer. $E_∩(\\t{ana})=\\{\\t{leer}\\}$.',
'Diferencia: al quitar de $A$ lo que está en $B$ queda $A−B=\\{\\t{escribir},\\t{publicar}\\}$.',
'Diferencia simétrica: en $B−A$ solo está responder_tickets. Al unirlo con $A−B$ se obtiene $A△B$ = {escribir, publicar, responder_tickets}.',
'Cota: $|A|+|B|=3+2=5$ y $|A∪B|=4$. Como $4<5$, los grupos no son disjuntos. La diferencia es 1, el permiso repetido.',
'Máscaras: con el orden leer, escribir, publicar, responder_tickets, $φ(A)=0111$ y $φ(B)=1001$. El XOR es $1110$, que corresponde a los bits 1, 2 y 3: escribir, publicar y responder_tickets. Coincide con el paso 4.'],True)
P('La Tabla 8 contrasta estos valores con la salida del programa.')
Tab('Contraste entre el cálculo a mano y el programa',['Cálculo','Resultado a mano','Salida del programa','¿Coincide?'],[
['$A∪B$','leer, escribir, publicar, responder_tickets','{escribir, leer, publicar, responder_tickets}','Sí'],
['$A∩B$','leer','{leer}','Sí'],['$A−B$','escribir, publicar','{escribir, publicar}','Sí'],
['$A△B$','escribir, publicar, responder_tickets','{escribir, publicar, responder_tickets}','Sí'],
['Suma, unión, disjuntos','5, 4, no','(5, 4, False)','Sí'],['$φ(A)⊕φ(B)$','1110','0b1110','Sí']],[3.2,4.9,5.4,2],9.5)
H('5.3 Casos derivados del modelo',2)
P('La Tabla 9 describe una selección de casos con su entrada y su salida esperada. En todos, la salida obtenida fue la esperada.')
Tab('Casos de prueba derivados del modelo',['Caso','Entrada','Salida esperada','Resultado'],[
['Proposición 1','Las 4096 ternas con $|U|=4$ y los 24 órdenes de 4 grupos','Igualdad en todos','Pasa'],
['Proposición 2','Las 4096 ternas con $|U|=4$','Cota cierta; igualdad solo si son disjuntos','Pasa'],
['Proposición 3','16 conjuntos, 256 pares y 4096 ternas','Se cumplen las cinco condiciones de grupo abeliano','Pasa'],
['Proposición 4','4 cambios revertidos en sus 24 órdenes','Se recupera el estado inicial','Pasa'],
['Observación 3','Revocar y otorgar publicar; revertir el primero','$\\{\\t{leer}\\}$','Pasa'],
['Proposición 5','16 máscaras y 256 pares','$φ$ biyectiva; $△$, $∪$ y $∩$ corresponden a XOR, OR y AND','Pasa'],
['Conjunto vacío','$∅∪∅$, $U∩∅$, $U−U$','$∅$ en los tres','Pasa'],
['Usuario sin grupos','$k=0$','$E_∪=E_∩=∅$','Pasa'],
['Un solo grupo','$k=1$','$E_∪=E_∩=P(G)$','Pasa'],
['Repetidos y colisiones','1000 permisos insertados dos veces','1000 elementos','Pasa'],
['Entradas no válidas','Grupo repetido, cambio inexistente o ya revertido, permiso fuera de $U$','Error controlado','Pasa']],[3.1,5.2,5.2,2],9.5)
H('5.4 Cobertura',2)
P('La cobertura se midió con pytest-cov sobre `src/permisos`. La Figura 4 reproduce la salida de la última ejecución: pasan las 19 pruebas y la cobertura de sentencias es 98,76 %, por encima del 70 % exigido. El archivo `pytest.ini` hace fallar la ejecución si baja de ese límite.')
Fig(F+'pytest.png',14.5,'Salida de `pytest`. Las dos líneas sin cubrir son la comparación con un objeto de otro tipo y la representación textual del conjunto')
H('5.5 Verificación semiformal',2)
P('La relación entre el modelo y el código se estableció en tres pasos. Primero, `test_operaciones_segun_definicion` toma cada par $A,B$ y cada $x∈U$, y compara la pertenencia en el resultado con el predicado de la Definición 4. Esto enlaza el código con las definiciones, que son el punto de partida de todas las demostraciones. Segundo, el ciclo que calcula $E_∪$ tiene como invariante el Corolario 1. Tercero, cada proposición tiene al menos una prueba con su número en el nombre.')
P('La verificación tiene un hueco conocido. Las pruebas exhaustivas usan $|U|=4$, donde la tabla no llega a redimensionarse. El comportamiento con tablas grandes se revisa con las pruebas de colisiones y de reparto de claves, que no son exhaustivas.')
# ---------------- 6
H('6. Resultados y análisis',1,True)
H('6.1 Escenario de demostración',2)
P('El programa `demo_cli.py` usa tres grupos: Editor, con {leer, escribir, publicar}; Soporte, con {leer, responder_tickets}; y Admin-Junior, con {leer, escribir, gestionar_usuarios}. La usuaria ana pertenece a Editor y Soporte, y beto a Admin-Junior. La Tabla 10 recoge la salida.')
Tab('Resultados de la demostración',['Paso','Resultado'],[
['$E_∪(\\t{ana})$ inicial','{escribir, leer, publicar, responder_tickets}'],
['$E_∩(\\t{ana})$ inicial','{leer}'],
['$E_∪(\\t{ana})△E_∪(\\t{beto})$','{gestionar_usuarios, publicar, responder_tickets}'],
['Cota con los tres grupos','Unión de 5 permisos, suma 8; no son disjuntos'],
['ana entra a Admin-Junior','$E_∪$ suma gestionar_usuarios; $E_∩$ sigue siendo {leer}'],
['Cambio 1: revocar publicar de Editor','$D_1$ = {publicar}'],
['Cambio 2: otorgar leer y archivar a Editor','$D_2$ = {archivar}, porque leer ya estaba'],
['Revertir el cambio 1','P(Editor) = {archivar, escribir, leer, publicar}']],[6.2,9.3])
P('El último paso resuelve el problema planteado en la introducción. Editor recupera publicar y conserva archivar, que se otorgó después del error.')
P('La cota también da información útil para diseñar los roles. Los tres grupos suman 8 permisos y solo 5 son distintos. Las 3 repeticiones salen de leer, que está en los tres grupos, y de escribir, que está en dos. Un administrador podría mover leer a un grupo base.')
H('6.2 Rendimiento',2)
P('Se midieron las operaciones con conjuntos de $m$ elementos que comparten la mitad. Cada valor de la Tabla 11 es la mediana de 51 repeticiones en un equipo con procesador AMD Ryzen 5 5600H, Windows 11 y Python 3.14. El programa `src/medir.py` repite la medición. La Figura 5 muestra los mismos datos.')
Tab('Tiempo mediano según el tamaño de los conjuntos',['$m$','$A∪B$ (ms)','$A∩B$ (ms)','$A△B$ (ms)','XOR de máscaras (µs)','Cubeta más larga'],[[str(int(r[0])),es(r[1],1),es(r[2],1),es(r[3],1),es(r[4],2),str(int(r[5]))] for r in rows],[1.9,2.5,2.5,2.5,3.5,2.6])
Fig(F+'tiempos.png',12.2,'Tiempo mediano de las operaciones según el tamaño de cada conjunto')
P('Al duplicar $m$, la unión tarda entre 2,0 y 2,2 veces más en cada paso, como corresponde a un costo lineal. De $m=250$ a $m=8000$ el tamaño se multiplica por 32 y el tiempo de la unión por 41. Hay un exceso sobre la proporción exacta; puede deberse a la memoria caché, aunque no se hizo una medición que lo confirme. La diferencia simétrica cuesta cerca del doble que la unión porque recorre ambos conjuntos para las dos diferencias y después une los resultados.')
P('El XOR de máscaras con $m=8000$ toma 0,18 µs frente a 110,6 ms de la diferencia simétrica en la tabla. La comparación necesita dos aclaraciones. La máscara opera sobre enteros que el intérprete procesa en código compilado, mientras que la tabla hash ejecuta instrucciones de Python. Además, el tiempo no incluye la conversión con $φ$, que recorre todo el universo. La ventaja se aprovecha cuando los conjuntos se mantienen como máscaras durante muchas operaciones.')
H('6.3 Cumplimiento de las propiedades y casos extremos',2)
P('Ninguna de las pruebas exhaustivas encontró un contraejemplo a las proposiciones. En los extremos, el conjunto vacío funcionó como neutro de la diferencia simétrica, y el universo completo tuvo la máscara $2^n−1$. El usuario sin grupos no recibió permisos con ninguna política, según la decisión tomada en la Definición 5.')
P('El defecto de la función hash deja una lección sobre el alcance de las demostraciones. Con la base 257 las proposiciones seguían siendo ciertas y todas las pruebas pasaban, porque el resultado de cada operación era correcto. Fallaba la hipótesis del análisis de complejidad, que supone un buen reparto de las claves. Solo la medición lo mostró.')
H('6.4 Límite de la reversión',2)
P('La Proposición 4 garantiza que la reversión es correcta como operación algebraica. La Observación 3 muestra que eso no siempre coincide con lo que espera quien administra el sistema. Si publicar se revocó y luego se volvió a otorgar, revertir solo la revocación lo quita. En un sistema real esto podría retirar un acceso necesario o, en el caso inverso, devolver uno que se había revocado a propósito.')
P('La Observación 2 indica cuándo no hay riesgo: ningún cambio posterior vigente debe tocar los mismos permisos. La condición $D_j∩D_i=∅$ se puede calcular con la intersección que ya existe en el núcleo. La versión actual no avisa al usuario cuando no se cumple, y esa es la mejora más urgente.')
# ---------------- 7
H('7. Conclusiones y trabajo futuro',1,True)
H('7.1 Conclusiones',2)
P('Se presenta una conclusión por cada objetivo específico.',keep=True)
L(['**Formalización: alcanzado.** Diez definiciones cubren los grupos, los usuarios, las dos políticas, la revocación y los cambios. Escribirlas obligó a decidir qué pasa con un usuario sin grupos, caso que el anteproyecto excluía y en el que la convención habitual habría dado acceso total.',
'**Demostraciones: alcanzado.** Se probó que la unión es conmutativa y asociativa, y que el ciclo del programa calcula la unión de todos los grupos. Se completó la Proposición 2 con la condición de igualdad para cualquier cantidad de conjuntos, que faltaba en el anteproyecto.',
'**Implementación: alcanzado.** El núcleo usa una tabla hash propia y no depende de `set`, de `dict` ni de bibliotecas externas. Cada operación puede leerse junto a su definición. El costo es la velocidad, porque la tabla se ejecuta como código interpretado.',
'**Validación: alcanzado.** Las 19 pruebas pasan con una cobertura del 98,76 % del núcleo. Las proposiciones 1, 2, 3 y 5 se comprobaron de forma exhaustiva en un universo de cuatro permisos, y la 4 en los 24 órdenes posibles de cuatro cambios.',
'**Integración de la Unidad 4: alcanzado, con un límite.** La estructura $(𝒫(U),△)$ permite revertir cualquier cambio con la misma operación que lo aplicó y sin guardar copias. Cuando dos cambios tocan el mismo permiso, el resultado puede no ser el que espera el administrador.'],True)
H('7.2 Reflexión crítica',2)
P('El modelo describe bien la combinación de permisos, pero simplifica el contexto. No distingue quién hizo un cambio ni por qué, y trata todos los permisos como equivalentes, aunque leer y eliminar usuarios no tienen el mismo riesgo. Los datos no se guardan entre ejecuciones. Las mediciones se hicieron en un solo equipo y con nombres generados de forma regular, así que sirven para ver la tendencia de crecimiento y no como referencia general de velocidad.')
H('7.3 Trabajo futuro',2)
L(['**Aviso de solapamiento al revertir.** Antes de revertir $D_j$, calcular $D_j∩D_i$ para cada cambio posterior vigente del mismo grupo y pedir confirmación si alguno no es vacío. Resuelve el límite de la sección 6.4 con operaciones que ya existen.',
'**Jerarquía de roles.** Permitir que un grupo herede los permisos de otro, como en los modelos de Sandhu et al. (1996). Requiere modelar la herencia como un orden parcial y comprobar que no haya ciclos, lo que conectaría el proyecto con relaciones y grafos.',
'**Permisos negativos.** Asociar a cada grupo un conjunto de prohibiciones $N(G)$ y definir los permisos efectivos como la unión de los permisos menos la unión de las prohibiciones. Habría que demostrar que el resultado sigue sin depender del orden de los grupos.'],True)
# ---------------- 8
H('8. Referencias',1,True)
for t in ['Cormen, T. H., Leiserson, C. E., Rivest, R. L., & Stein, C. (2022). *Introduction to algorithms* (4.ª ed.). MIT Press.',
'Epp, S. S. (2020). *Discrete mathematics with applications* (5.ª ed.). Cengage.',
'Ferraiolo, D. F., & Kuhn, D. R. (1992). Role-based access controls. En *Proceedings of the 15th National Computer Security Conference* (pp. 554–563). https://csrc.nist.gov/pubs/conference/1992/10/13/rolebased-access-controls/final',
'Ferraiolo, D. F., Sandhu, R., Gavrila, S., Kuhn, D. R., & Chandramouli, R. (2001). Proposed NIST standard for role-based access control. *ACM Transactions on Information and System Security*, *4*(3), 224–274. https://doi.org/10.1145/501978.501980',
'Gallian, J. A. (2021). *Contemporary abstract algebra* (10.ª ed.). Chapman and Hall/CRC.',
'Grimaldi, R. P. (2004). *Discrete and combinatorial mathematics: An applied introduction* (5.ª ed.). Pearson Addison-Wesley.',
'Halmos, P. R. (1974). *Naive set theory*. Springer. https://doi.org/10.1007/978-1-4757-1645-0 (Obra original publicada en 1960)',
'Myers, G. J., Sandler, C., & Badgett, T. (2011). *The art of software testing* (3.ª ed.). Wiley.',
'pytest-dev. (s. f.). *pytest documentation*. Recuperado el 13 de diciembre de 2026, de https://docs.pytest.org/',
'Rosen, K. H. (2019). *Discrete mathematics and its applications* (8.ª ed.). McGraw-Hill Education.',
'Sandhu, R. S., Coyne, E. J., Feinstein, H. L., & Youman, C. E. (1996). Role-based access control models. *Computer*, *29*(2), 38–47. https://doi.org/10.1109/2.485845']: P(t,style='Referencia')
# ---------------- 9 IEEE
def newsec(cols,kind=WD_SECTION.NEW_PAGE,ieee=False):
    s=d.add_section(kind); margins(s); s.different_first_page_header_footer=False
    if ieee: s.top_margin=Cm(1.9); s.bottom_margin=Cm(2.5); s.left_margin=s.right_margin=Cm(1.65)
    c=s._sectPr.find(qn('w:cols'))
    if c is None: c=OxmlElement('w:cols'); s._sectPr.append(c)
    c.set(qn('w:num'),str(cols)); c.set(qn('w:space'),'360'); return s
newsec(1,ieee=True)
h=H('9. Artículo técnico',1); h.paragraph_format.space_after=Pt(6)
def ic(t,sz,a=3):
    p=d.add_paragraph(); p.alignment=AL.CENTER; p.paragraph_format.line_spacing=1; p.paragraph_format.space_after=Pt(a); rich(p,t,sz); return p
ic('Reversión de cambios de permisos mediante el grupo abeliano de la diferencia simétrica',20,a=8)
ic('Erick R. Alvear, Henry D. Sinaluisa, Leonel A. Valdiviezo, Erick J. Toaquiza, Sandro M. Grefa y German J. Viteri',11)
ic('*Carrera de Software, Facultad de Informática y Electrónica*',10,a=1); ic('*Escuela Superior Politécnica de Chimborazo*, Riobamba, Ecuador',10,a=1); ic('eralvear@espoch.edu.ec',9,a=10)
newsec(2,WD_SECTION.CONTINUOUS,True)
def I(t,ind=True):
    p=d.add_paragraph(); p.paragraph_format.line_spacing=1; p.paragraph_format.space_after=Pt(3)
    if ind: p.paragraph_format.first_line_indent=Cm(.36)
    rich(p,t,10)
    return p
def IH(t):
    p=d.add_paragraph(); p.alignment=AL.CENTER; p.paragraph_format.line_spacing=1; p.paragraph_format.space_before=Pt(8); p.paragraph_format.space_after=Pt(4); p.paragraph_format.keep_with_next=True
    r=p.add_run(t); r.font.size=Pt(10); r.font.small_caps=True
def IB(t):
    p=d.add_paragraph(); p.paragraph_format.line_spacing=1; p.paragraph_format.space_after=Pt(6); rich(p,t,9)
    for r in p.runs: r.bold=True
IB('*Resumen*. En los sistemas con control de acceso basado en roles, deshacer un cambio antiguo de permisos sin perder los posteriores no es inmediato. Este trabajo modela los permisos de cada rol como subconjuntos de un universo finito y cada cambio como un elemento del grupo abeliano formado por el conjunto potencia con la diferencia simétrica. Se demuestra que los cambios pueden revertirse en cualquier orden y que la representación con máscaras de bits es isomorfa al modelo. Una implementación en Python con tabla hash propia pasa 19 pruebas automatizadas, con 98,76 % de cobertura, y muestra un crecimiento lineal del tiempo hasta 8000 permisos. Se identifica una condición que garantiza que la reversión coincida con lo que espera el administrador.')
IB('*Palabras clave*: control de acceso, RBAC, diferencia simétrica, grupo abeliano, máscara de bits')
IH('I. Introducción')
I('El control de acceso basado en roles (RBAC) asigna permisos a roles y roles a usuarios [1]. Los modelos posteriores agregaron jerarquías y restricciones [2], y la propuesta de estándar del NIST añadió una especificación funcional de las operaciones administrativas [3].')
I('Administrar esos permisos implica corregir errores. Si se revoca un permiso por equivocación y el error se detecta varios cambios después, restaurar una copia anterior elimina también los cambios correctos. Este trabajo trata la reversión selectiva con una estructura algebraica elemental: el grupo abeliano $(𝒫(U),△)$.')
I('Se presentan una formulación de los cambios como elementos de ese grupo, la demostración de que pueden revertirse en cualquier orden, una condición suficiente para que el resultado sea el esperado por el administrador y una implementación verificada.')
IH('II. Modelo')
I('Sea $U$ un universo finito de $n$ permisos. Cada rol $G$ tiene un conjunto $P(G)⊆U$. Los permisos efectivos de un usuario con roles $G_1,…,G_k$ son la unión de los $P(G_i)$ con la política permisiva y su intersección con la restrictiva. Un usuario sin roles no recibe permisos.')
I('La diferencia simétrica $A△B=(A−B)∪(B−A)$ contiene los elementos que están en exactamente uno de los dos conjuntos. Su función característica es la suma módulo 2 de las funciones características de $A$ y $B$. De ahí se obtiene el primer resultado.')
I('*Proposición 1.* $(𝒫(U),△)$ es un grupo abeliano con neutro $∅$ y cada elemento es su propio inverso.')
I('*Demostración.* La cerradura es inmediata. La asociatividad y la conmutatividad se heredan de la suma en $ℤ_2$, aplicada a cada elemento de $U$. Por la definición, $A△∅=A$ y $A△A=∅$. ∎')
I('Un cambio que lleva un rol del estado $A$ al estado $B$ se representa con $D=A△B$, la única solución de $A△X=B$. Un historial es la sucesión $S_i=S_{i-1}△D_i$.')
I('*Proposición 2.* Para todo historial de $m$ cambios y todo $j$, $S_m△D_j$ es el estado que resulta de aplicar a $S_0$ todos los cambios excepto $D_j$. Al operar con todos los cambios, en cualquier orden, se recupera $S_0$.')
I('*Demostración.* Por inducción sobre $m$, $S_m=S_0△D_1△…△D_m$. Al operar con $D_j$, la Proposición 1 permite juntar sus dos apariciones, que se cancelan. Repetir el argumento para cada cambio deja solo $S_0$. ∎')
I('La unión no permite este procedimiento. Si $A≠∅$, no existe $B$ tal que $A∪B=∅$, de modo que ningún conjunto no vacío tiene inverso.')
I('*Proposición 3.* La función $φ$ que asigna a cada subconjunto su cadena de bits es un isomorfismo de $(𝒫(U),△)$ en $(ℤ_2^n,⊕)$.')
I('*Demostración.* El bit $i$ de $φ(A△B)$ es la suma módulo 2 de los bits $i$ de $φ(A)$ y $φ(B)$, así que $φ$ es un homomorfismo. Es inyectiva porque un conjunto queda determinado por su función característica, y sobreyectiva porque cada cadena define un subconjunto. ∎')
IH('III. Condición de reversión segura')
I('La Proposición 2 conserva los demás conjuntos $D_i$, no la intención de quien los aplicó. Si $S_0=\\{r,w\\}$ y se aplican $D_1=\\{w\\}$, que revoca $w$, y $D_2=\\{w\\}$, que lo vuelve a otorgar, al revertir solo $D_1$ queda $\\{r\\}$.')
I('Si $D_j∩D_i=∅$ para todo $i>j$, el problema no aparece. Un permiso de $D_j$ no fue modificado después y vuelve al estado previo al cambio $j$; un permiso fuera de $D_j$ no se altera. La condición puede comprobarse con $m−j$ intersecciones.')
IH('IV. Implementación')
I('El núcleo está escrito en Python sin los tipos `set` ni `dict`. Cada conjunto es una tabla hash con encadenamiento, función hash polinomial módulo $2^{31}−1$ y factor de carga máximo de 0,75. Con un buen reparto de claves, la pertenencia toma tiempo esperado $O(1)$ [4], y la unión y la diferencia simétrica toman $Θ(|A|+|B|)$.')
I('Cada modificación calcula $D$ a partir del estado real del rol. Así, otorgar un permiso que ya existía produce $D=∅$ y revertirlo no tiene efecto. Una interfaz web muestra el historial y delega los cálculos en el núcleo.')
IH('V. Resultados')
I('Las propiedades de las proposiciones 1 y 3 se comprobaron sobre todos los subconjuntos de un universo de cuatro permisos: 16 conjuntos, sus 256 pares y, para la asociatividad, sus 4096 ternas. Para la Proposición 2 se revirtieron cuatro cambios en sus 24 órdenes posibles. No se encontraron contraejemplos. El banco completo tiene 19 pruebas y cubre el 98,76 % del núcleo.')
I('La Tabla I presenta la mediana de 51 mediciones en un procesador AMD Ryzen 5 5600H, con conjuntos de $m$ elementos que comparten la mitad.')
p=d.add_paragraph(); p.alignment=AL.CENTER; p.paragraph_format.line_spacing=1; p.paragraph_format.keep_with_next=True; p.paragraph_format.space_before=Pt(4); p.paragraph_format.space_after=Pt(3); r=p.add_run('Tabla I. Tiempo mediano en milisegundos'); r.font.size=Pt(8)
Tab('',['$m$','$A∪B$','$A∩B$','$A△B$'],[[str(int(r[0])),es(r[1],1),es(r[2],1),es(r[3],1)] for r in rows],[1.6,2,2,2],9,cap=False)
I('El tiempo de la unión aumenta entre 2,0 y 2,2 veces cada vez que se duplica $m$, lo que concuerda con el análisis lineal. Con máscaras de bits, el XOR de dos conjuntos de 8000 permisos toma 0,18 µs, sin contar la conversión.')
I('La medición también reveló un defecto que las pruebas funcionales no detectaban. Con la base 257 en la función hash, una cubeta llegaba a 30 elementos para $m=8000$; con la base 131 el máximo es 4. El resultado de las operaciones era correcto en ambos casos, pero la primera versión no cumplía la hipótesis de buen reparto que usa el análisis.')
IH('VI. Conclusiones')
I('Representar los cambios de permisos con la diferencia simétrica permite revertir cualquiera de ellos con la misma operación que lo aplicó y sin guardar estados anteriores. La garantía es algebraica: cuando dos cambios afectan al mismo permiso, conviene pedir confirmación antes de revertir. El siguiente paso es incorporar ese aviso y estudiar la reversión en modelos con jerarquía de roles.')
IH('Referencias')
for t in ['[1] D. F. Ferraiolo and D. R. Kuhn, “Role-based access controls,” in *Proc. 15th Nat. Comput. Secur. Conf.*, Baltimore, MD, USA, 1992, pp. 554–563.',
'[2] R. S. Sandhu, E. J. Coyne, H. L. Feinstein, and C. E. Youman, “Role-based access control models,” *Computer*, vol. 29, no. 2, pp. 38–47, Feb. 1996.',
'[3] D. F. Ferraiolo, R. Sandhu, S. Gavrila, D. R. Kuhn, and R. Chandramouli, “Proposed NIST standard for role-based access control,” *ACM Trans. Inf. Syst. Secur.*, vol. 4, no. 3, pp. 224–274, Aug. 2001.',
'[4] T. H. Cormen, C. E. Leiserson, R. L. Rivest, and C. Stein, *Introduction to Algorithms*, 4th ed. Cambridge, MA, USA: MIT Press, 2022.']:
    p=d.add_paragraph(); p.paragraph_format.line_spacing=1; p.paragraph_format.space_after=Pt(2); p.paragraph_format.left_indent=Cm(.6); p.paragraph_format.first_line_indent=Cm(-.6); rich(p,t,8)
# ---------------- 10 Anexos
newsec(1,WD_SECTION.CONTINUOUS,True); p=d.add_paragraph(); p.paragraph_format.line_spacing=Pt(1); p.paragraph_format.space_after=Pt(0)   # equilibra las columnas
newsec(1)
H('10. Anexos',1)
H('Anexo A. Matriz de atención de observaciones del anteproyecto',2)
P('El anteproyecto fue calificado el 4 de noviembre de 2026 con 85,89 sobre 100 y la resolución Aprobado. Las observaciones 1 a 4 son las que la docente numeró; las observaciones 5 a 7 provienen de las justificaciones de cada criterio.')
Tab('',['N.º','Observación recibida','Acción tomada','Sección modificada','Verificado por'],[
['1','Incorporar el Anexo C de declaración de uso de IA, firmado por los seis integrantes.','Se agregó la declaración, con cada uso y su verificación, y se menciona en el cuerpo del informe. [COMPLETAR: firmas]','4.5 y Anexo B','[COMPLETAR]'],
['2','Cerrar las fechas internas marcadas como «por confirmar» una vez publicado el cronograma del aula virtual.','[COMPLETAR: anotar las fechas en la sección 4.5]','4.5','[COMPLETAR]'],
['3','Ampliar la metodología: número de sprints, duración y evidencia prevista del trabajo colaborativo.','Se agregó una sección con las etapas, el flujo de ramas y la evidencia. [COMPLETAR: datos de los sprints]','4.5 y Anexo E','[COMPLETAR]'],
['4','Ajustar la extensión al rango de 4 a 6 páginas de cuerpo.','El rango corresponde al documento de la Fase I. El informe final tiene el suyo, de 20 a 30 páginas, y su cuerpo ocupa 26 páginas.','Todo el informe','[COMPLETAR]'],
['5','No formula pregunta de investigación explícita.','Se formuló la pregunta y se indicó dónde se responde.','1.1','[COMPLETAR]'],
['6','Profundidad adecuada, aunque el aparato conjuntista exige menos que otras líneas.','Se pasó de dos a cinco proposiciones y se integró la Unidad 4: grupo abeliano, reversión de cambios e isomorfismo con máscaras de bits.','2.4 a 2.7','[COMPLETAR]'],
['7','La metodología está expuesta en un solo párrafo: no identifica fases ni sprints.','Se identificaron las tres etapas del trabajo. Los sprints se tratan en la observación 3.','4.5','[COMPLETAR]']],[1,4.8,5.6,2,2.3],9.5,cap=False)
P('La revisión hecha para este informe llevó además a estos cambios respecto del anteproyecto y del borrador:',keep=True)
L(['La condición de igualdad de la Proposición 2 se demostró para cualquier cantidad de conjuntos (sección 2.4).','La definición de pertenencia admite usuarios sin grupos (sección 2.1).','La tabla hash dejó de apoyarse en `dict` y `set` (sección 4.1).','La complejidad de los permisos efectivos pasó de $O(k·m)$ a $O(k|U|)$ (sección 3.4).','Se retiró una referencia con autoría equivocada y se corrigió la edición citada de Halmos (sección 8).'])
H('Anexo B. Declaración de autoría y uso de inteligencia artificial',2)
P('Para este trabajo se usó Claude Code, de Anthropic, con el modelo Claude Opus 5.5. La Tabla 12 detalla en qué partes.')
Tab('Uso de inteligencia artificial',['Parte del trabajo','Qué hizo la herramienta','Cómo se verificó'],[
['Informe y artículo','Generó la redacción completa a partir del instructivo, el anteproyecto y el borrador del grupo','Revisión a cargo de E. Alvear y G. Viteri. [COMPLETAR: confirmar que se hizo y qué se corrigió]'],
['Demostraciones','Completó la condición de igualdad de la Proposición 2 y redactó las proposiciones 3, 4 y 5 con sus corolarios y observaciones','Pruebas automatizadas sobre casos concretos. Revisión a mano de las cinco proposiciones a cargo de H. Sinaluisa. [COMPLETAR: confirmar que se hizo]'],
['Código','Reescribió el núcleo y generó el historial de cambios, las máscaras, el servidor y la conexión de la interfaz web','Ejecución de `pytest`, de la demostración y de la interfaz. Lectura del núcleo a cargo de L. Valdiviezo y de la interfaz a cargo de E. Toaquiza. [COMPLETAR: confirmar que se hizo]'],
['Pruebas, mediciones y figuras','Generó el banco de pruebas, el programa de medición y las gráficas','Los resultados provienen de ejecuciones reales, guardadas en `docs/mediciones`. Repetición de `pytest` a cargo de S. Grefa. [COMPLETAR: confirmar que se hizo]'],
['Bibliografía','Sugirió fuentes y comprobó en línea los datos de los libros y artículos','Consulta de las 11 fuentes a cargo de G. Viteri. [COMPLETAR: confirmar que se hizo]'],
['Anteproyecto (Fase I)','Según el borrador del grupo, redactó una primera versión de la formalización y del código','Consulta al grupo a cargo de E. Alvear. [COMPLETAR: herramienta usada y quién revisó]']],[3.6,6.6,5.3],9.5)
P('Los integrantes declaramos que esta información es verídica y que comprendemos y podemos explicar el contenido entregado.',keep=True)
Tab('',None,[['Erick R. Alvear','Firma: __________________','Henry D. Sinaluisa','Firma: __________________'],['Leonel A. Valdiviezo','Firma: __________________','Erick J. Toaquiza','Firma: __________________'],['Sandro M. Grefa','Firma: __________________','German J. Viteri','Firma: __________________']],[3.4,4.4,3.4,4.4],9,cap=False)
H('Anexo C. Coevaluación y factor de ajuste',2)
P('Cada integrante califica a sus compañeros y a sí mismo de 1 (nunca) a 4 (siempre) en los cinco criterios. El formato se entrega firmado junto con el informe final.')
Tab('',['Criterio','Alvear','Sinaluisa','Valdiviezo','Toaquiza','Grefa','Viteri'],[[c]+['']*6 for c in ['Asistió y participó en las reuniones del grupo','Cumplió las tareas asignadas en el plazo acordado','Aportó al desarrollo matemático y a la simulación','Contribuyó a la redacción y a la revisión del documento','Puede explicar y defender el trabajo completo','**Total (sobre 20)**']],[5,1.7,1.8,1.9,1.8,1.6,1.7],9.5,cap=False)
H('Anexo D. Manual de instalación y uso',2)
P('Requisitos: Python 3.10 o superior y un navegador web. Los comandos se ejecutan desde la raíz del repositorio.',keep=True)
Code('''git clone https://github.com/usuaeaeeas/gestor-permisos-conjuntos
cd gestor-permisos-conjuntos
pip install -r requirements-dev.txt    # solo para las pruebas
pytest                                 # pruebas y cobertura
python src/demo_cli.py                 # demostración en consola
python src/servidor.py                 # interfaz en http://127.0.0.1:8000''',9)
P('En la interfaz web, la columna izquierda contiene los grupos. La × junto a un permiso lo revoca, y el campo de texto otorga uno nuevo. En la derecha se elige el usuario, los grupos a los que pertenece y la política. Cada cambio de permisos aparece en el historial con un botón Revertir. Si aparece el aviso «Sin conexión con el núcleo», hay que iniciar el servidor.')
H('Anexo E. Historial de commits',2)
P('[COMPLETAR: insertar las capturas del historial de commits, las ramas y los pull requests del repositorio.]')
out=sys.argv[1]; d.save(out); print('tablas',TN,'figuras',FN)
