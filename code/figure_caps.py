"""Draw one forest plot from the frozen supplement. No person records required."""
from pathlib import Path
import csv
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Rectangle
plt.rcParams.update({'font.family':'DejaVu Sans','axes.unicode_minus':True})
data={(r['specification'],int(r['cap'])):r for r in csv.DictReader(open('supplement/results/cap_effects.csv')) if r['component']=='gap'}
assert len(data)==12
navy='#132F47';teal='#006E65';blue='#445F92';slate='#476379';faint='#F1F6F7'
fig=plt.figure(figsize=(12,7.35),facecolor='white')
L=.299;right=.878;top=.785;bot=.146
ax=fig.add_axes([L,bot,right-L,top-bot])
def label(x,y,s,sz=12,c=navy,bold=False,ha='left'):
    fig.text(x,y,s,fontsize=sz,color=c,weight='bold' if bold else 'normal',ha=ha,va='center')
label(.015,.954,'How the repeat-minus-first gap changes with the visit cap',19,navy,True)
label(.015,.898,'Lottery selection effect on repeat visits minus first visits per 1,000 adults',12,slate)
ax.set_xlim(-20,60);ax.set_ylim(0,12)
ax.set_xticks(range(-20,61,10))
ax.set_yticks([]);ax.spines[:].set_visible(False)
ax.tick_params(axis='x',labelsize=11,colors=navy,pad=7,length=0)
ax.set_facecolor('none')
def line(x0,x1,y,c,width):
    fig.add_artist(Line2D([x0,x1],[y,y],color=c,lw=width,transform=fig.transFigure,solid_capstyle='butt'))
def ypos(y):return bot+y*(top-bot)/12
for k in [0,2]:
    fig.add_artist(Rectangle((.009,ypos(9-3*k)),.982,3*(top-bot)/12,color=faint,transform=fig.transFigure,zorder=-2))
for x in range(-20,61,10):
    ax.axvline(x,c=navy if x==0 else '#D2DEE3',lw=1.45 if x==0 else .7,zorder=0)
for y in (3,6,9):line(.01,.99,ypos(y),'#C7D7DB',.9)
for y in (top,bot):line(.01,.99,y,navy,1)
label(.023,.821,'CAP',10,teal,True);label(.093,.821,'SPECIFICATION',10,teal,True)
label(.98,.821,'GAP',10,teal,True,'right')
line(L,L+.045,.821,teal,5.6)
label(L+.055,.821,'Pointwise 95%',11,navy,True)
line(.527,.575,.821,blue,1.8)
for x in [.527,.575]:fig.add_artist(Line2D([x,x],[.813,.829],color=blue,lw=1.65,transform=fig.transFigure))
label(.585,.821,'Simultaneous 95%  ·  12 gaps',11,navy,True)
for i,k in enumerate(range(2,6)):
    label(.04,ypos(10.5-3*i),str(k),17,navy,True,'center')
    for j,(spec,title) in enumerate([('adjusted','Common adjusted'),('design','Design only'),('person_share','Person shares')]):
        y=11.5-i*3-j
        row=data[spec,k]
        a,l,u,ll,uu=[float(row[col]) for col in ('estimate','lower95','upper95','lower_family95','upper_family95')]
        assert -20<ll<l<a<u<uu<60
        label(.093,ypos(y),title,11.4,navy,j==0)
        ax.hlines(y,ll,uu,color=blue,lw=1.7,zorder=1)
        ax.vlines([ll,uu],y-.16,y+.16,color=blue,lw=1.55)
        ax.hlines(y,l,u,color=teal,lw=5.5,zorder=2)
        ax.scatter([a],[y],color=navy,s=85,edgecolors='white',linewidth=1.15,zorder=3)
        label(.981,ypos(y),f'{a:+.2f}'.replace('-','−'),12,navy,j==0,'right')
label(.015,.051,'Below zero, the first-visit contribution is larger. Above zero, the cumulative repeat contribution is larger.',11.5,slate)
label(.015,.018,'Same adults at every cap. The counted repeat visits change from visit 2 alone to visits 2 through 5.',11.5,slate)
fig.savefig('figures/06_counting_limits.png',dpi=220)
plt.close(fig)

