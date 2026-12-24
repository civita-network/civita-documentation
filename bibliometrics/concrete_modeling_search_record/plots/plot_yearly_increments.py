import pandas as pd, matplotlib.pyplot as plt, matplotlib.ticker as mt
d = pd.read_csv('concrete_modeling_counts.csv')
d['inc'] = d.modeling_papers.diff()
d = d.dropna()
BLUE, ORANGE, INK, INK2 = '#257de0', '#f47230', '#191919', '#666666'
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':12,'text.color':INK,
    'axes.labelcolor':INK2,'xtick.color':INK2,'ytick.color':INK2,'axes.edgecolor':'#bbbbbb'})
fig,a=plt.subplots(figsize=(10,5.6))
cols=[BLUE if v>=0 else ORANGE for v in d.inc]
a.bar(d.year,d.inc,color=cols,width=0.8)
a.axhline(0,color='#999999',lw=1)
for y,v in zip(d.year,d.inc):
    if abs(v)>=600 or v<0:
        a.annotate(f'{int(v):+,}',(y,v),xytext=(0,4 if v>=0 else -4),textcoords='offset points',
            ha='center',va='bottom' if v>=0 else 'top',fontsize=9.5,color=INK)
a.yaxis.set_major_formatter(mt.StrMethodFormatter('{x:,.0f}'))
a.set_ylabel('Change vs. previous year (publications)'); a.set_xlabel('Publication year')
a.set_xlim(1989.8,2026.2); a.set_ylim(d.inc.min()-180, d.inc.max()+180)
a.spines[['top','right']].set_visible(False)
a.grid(axis='y',color='#e6e6e6',lw=0.8); a.set_axisbelow(True)
fig.suptitle('Year-over-year change in concrete modeling publications, 1991–2025',
    x=0.01,ha='left',fontsize=13,fontweight='bold')
fig.text(0.01,0.015,'Increment = publications in year N minus publications in year N−1. Blue: increase; orange: decrease.\n'
    'Source: OpenAlex, title+abstract search; articles, conference papers and reviews. Retrieved Dec 2026; precision not yet validated.',
    fontsize=8.5,color=INK2)
fig.tight_layout(rect=(0,0.07,1,1))
fig.savefig('plots/concrete_modeling_yearly_increments.png',dpi=300,facecolor='white')
print(d[['year','inc']].to_string(index=False))
