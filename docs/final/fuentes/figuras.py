import csv,sys
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch,Circle
plt.rcParams.update({'font.family':['Times New Roman','Cambria Math','Segoe UI Symbol'],'font.size':11,'mathtext.fontset':'stix'})
F=sys.argv[1]; ink='#1f2933'; mut='#5b6770'
# arquitectura
f,ax=plt.subplots(figsize=(6.3,3.9)); ax.set_xlim(0,100); ax.set_ylim(0,64); ax.axis('off')
def box(x,y,w,h,t,s,fc):
    ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle='round,pad=0,rounding_size=1.5',fc=fc,ec=ink,lw=1))
    ax.text(x+w/2,y+h*.64,t,ha='center',va='center',fontweight='bold',color=ink,fontsize=10.5)
    ax.text(x+w/2,y+h*.3,s,ha='center',va='center',color=ink,fontsize=9)
def arr(a,b): ax.annotate('',b,a,arrowprops=dict(arrowstyle='-|>',color=ink,lw=1.1,shrinkA=0,shrinkB=0))
ax.add_patch(FancyBboxPatch((2,2),96,32,boxstyle='round,pad=0,rounding_size=1.5',fc='#f3f6fa',ec=mut,lw=1,ls='--'))
ax.text(4,31,'Núcleo: src/permisos (sin interfaz ni bibliotecas externas)',fontsize=9.5,color=mut,va='center')
box(34,18,32,10,'modelo.py','Grupo, Usuario, Gestor','#dbe6f5')
box(6,5,38,10,'conjunto.py','tabla hash; ∪, ∩, −, △','#dbe6f5')
box(56,5,38,10,'mascara.py','isomorfismo φ con $\\mathbb{Z}_2^n$','#dbe6f5')
box(2,50,28,11,'web/index.html','dibuja en el navegador','#ffffff')
box(36,50,28,11,'servidor.py','HTTP y JSON','#ffffff')
box(70,50,28,11,'demo_cli.py','consola','#ffffff')
arr((30,55.5),(36,55.5)); arr((50,50),(50,28)); arr((84,50),(62,28)); arr((42,18),(32,15)); arr((56,10),(44,10))
ax.text(51.5,41,'usa',fontsize=9,color=mut)
f.savefig(F+'/arq.png',dpi=220,bbox_inches='tight',pad_inches=.03)
# venn
f,ax=plt.subplots(figsize=(5,2.5)); ax.set_aspect('equal'); ax.axis('off'); ax.set_xlim(-4.6,4.6); ax.set_ylim(-2.2,2.5)
ax.add_patch(Circle((-1.2,0),2,fc='#3a56a8',alpha=.22)); ax.add_patch(Circle((1.2,0),2,fc='#1f8a7a',alpha=.22))
for x,c in((-1.2,'#3a56a8'),(1.2,'#1f8a7a')): ax.add_patch(Circle((x,0),2,fill=False,ec=c,lw=1.5))
ax.text(-1.5,2.2,'A = P(Editor)',ha='center'); ax.text(1.5,2.2,'B = P(Soporte)',ha='center')
ax.text(-2,0,'escribir\npublicar',ha='center',va='center',fontsize=10); ax.text(0,0,'leer',ha='center',va='center',fontsize=10); ax.text(2,0,'responder\n_tickets',ha='center',va='center',fontsize=10)
f.savefig(F+'/venn.png',dpi=220,bbox_inches='tight',pad_inches=.03)
# tiempos
R=[list(map(float,r)) for r in list(csv.reader(open('D:/Downloads/Proyecto_Final_G01/docs/mediciones/tiempos.csv')))[1:]]
m=[r[0] for r in R]
f,ax=plt.subplots(figsize=(6,3.2))
for k,n,c,mk in((3,'A △ B','#a04b3a','^'),(1,'A ∪ B','#3a56a8','o'),(2,'A ∩ B','#1f8a7a','s')):
    y=[r[k] for r in R]; ax.plot(m,y,color=c,marker=mk,ms=5,lw=1.8); ax.text(8150,y[-1],n,color=c,va='center')
ax.set_xlim(0,9100); ax.set_ylim(0); ax.set_xlabel('Elementos por conjunto, m'); ax.set_ylabel('Tiempo (ms)')
ax.spines[['top','right']].set_visible(False); ax.grid(axis='y',color='#e3e7eb',lw=.7); ax.set_axisbelow(True); ax.set_xticks([0,2000,4000,6000,8000])
f.savefig(F+'/tiempos.png',dpi=220,bbox_inches='tight',pad_inches=.03)
