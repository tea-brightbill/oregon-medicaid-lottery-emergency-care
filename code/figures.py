"""Draw report figures from the public aggregate evidence."""
from pathlib import Path
import csv
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import MultipleLocator
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':11,'axes.unicode_minus':True})
N='#162F48'; B='#33659B'; T='#00776D'; O='#A64A29'; S='#506478'
data={(r['specification'],r['estimand'],r['outcome']):r for r in csv.DictReader(open('results/effects.csv'))}
def plot(file,tag,rows,limits,step,xlabel,note,metric='ITT'):
    height=2.3+len(rows)*.56
    fig=plt.figure(figsize=(11.2,height),facecolor='white')
    left=.305;right=.758;bottom=1.08/height;top=1-.82/height
    ax=fig.add_axes([left,bottom,right-left,top-bottom])
    ax.set_xlim(*limits);ax.set_ylim(-.5,len(rows)-.5)
    ax.set_yticks([]);ax.spines[:].set_visible(False)
    ax.xaxis.set_major_locator(MultipleLocator(step))
    ax.tick_params(axis='x',length=0,labelsize=10,colors=S,pad=6)
    ax.grid(axis='x',lw=.75,color='#DCE3E7')
    ax.axvline(0,lw=1.4,color=N)
    fig.text(.009,1-.32/height,tag.upper(),fontsize=11,color=T,weight='bold')
    fig.text(.99,1-.32/height,'Estimate   [interval]',fontsize=11,color=N,weight='bold',ha='right')
    fig.add_artist(plt.Line2D([.01,.99],[1-.52/height]*2,transform=fig.transFigure,color=N,lw=1.15))
    for i,(name,s,o,c) in enumerate(rows):
        y=len(rows)-1-i
        r=data[s,metric,o];v,l,u=[1000*float(r[k]) for k in ('estimate','lower','upper')]
        if not i%2:ax.axhspan(y-.5,y+.5,color='#F3F7F8',zorder=-3)
        ax.plot([l,u],[y,y],lw=2.3,color=c,solid_capstyle='round')
        ax.scatter([l,u],[y,y],marker='|',s=73,color=c,lw=1.6,zorder=3)
        ax.scatter([v],[y],color=c,edgecolor='white',linewidth=1.15,s=108,zorder=4)
        yy=bottom+(y+.5)*(top-bottom)/len(rows)
        fig.text(.009,yy,name,va='center',fontsize=11.6,color=N,weight='bold' if c==T else 'normal')
        fig.text(.991,yy,(f'{v:.1f}   [{l:.1f}, {u:.1f}]').replace('-','−'),va='center',ha='right',fontsize=11.3,color=c,weight='bold')
    fig.text((left+right)/2,.51/height,xlabel,ha='center',fontsize=10.5,color=N,weight='bold')
    fig.text(.009,.085/height,note,fontsize=9.6,color=S)
    fig.savefig('figures/'+file+'.png',dpi=210)
    plt.close(fig)
def row(name,o,c=B,s='adjusted'):return (name,s,o,c)
plot('01_components','Lottery selection   /   common adjustment',[
row('First visits','A'),row('Second through fifth','R',T),row('Total through five','T',N),row('Repeat minus first','R_minus_A',O)],(-5,100),20,'Change per 1,000 adults','Household-clustered 95% intervals. The final row is a direct secondary comparison.')
plot('02_thresholds','People reaching each threshold',[
row(f'At least {i} visit'+('s' if i>1 else ''),'ge'+str(i),T if i!=4 else O) for i in range(1,6)],(-5,36),5,
'Additional adults per 1,000','Bonferroni family covering five thresholds at 95%. Intervals use 99% marginal coverage.')
plot('03_adjustment','Adjustment sensitivity',[row(label,o,c,s) for o,c in [('R',T),('R_minus_A',O)]
 for s,label in zip(['adjusted','design','person_share'],(['Repeat  /  adjusted','Repeat  /  size only','Repeat  /  person shares'] if o=='R' else ['Gap  /  adjusted','Gap  /  size only','Gap  /  person shares']))],
 (-10,75),10,'Change per 1,000 adults','Gap = repeat minus first. All specifications retain the same adults. Intervals are pointwise 95%.')
plot('04_caps','How the count definition changes the answer',[
 row('Visits 2–3','repeat_cap3'),row('Visits 2–5','R',T),row('Visits 2–22','repeat_released'),row('Visits 6–22 alone','above5_released',O)],(-5,150),25,'Change per 1,000 adults','Nested outcomes, not independent studies. The last two rows rely on the public upper-bin coding.')
plot('05_coverage','Coverage induced by lottery selection',[
row('First visits','A'),row('Second through fifth','R',T),row('Total through five','T',N),row('Repeat minus first','R_minus_A',O)],(-20,405),100,'Change per 1,000 compliers','Secondary IV analysis. Household-clustered 95% intervals do not capture uncertainty about identifying assumptions.','IV')
