import pandas as pd, matplotlib.pyplot as plt
d = pd.read_csv('concrete_modeling_counts.csv')
BLUE, INK, INK2 = '#257de0', '#191919', '#666666'
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':11,'text.color':INK,
    'axes.labelcolor':INK2,'xtick.color':INK2,'ytick.color':INK2,'axes.edgecolor':'#bbbbbb'})
fig,(a1,a2)=plt.subplots(1,2,figsize=(13,5.2))
a1.bar(d.year,d.modeling_papers,color=BLUE,width=0.8)
a1.set_title('Publications per year',loc='left',fontsize=13,fontweight='bold')
a1.set_ylabel('Number of publications')
import matplotlib.ticker as mt; a1.yaxis.set_major_formatter(mt.StrMethodFormatter('{x:,.0f}'))
a1.annotate(f'{d.modeling_papers.iloc[-1]:,}',(2025,d.modeling_papers.iloc[-1]),xytext=(0,4),
    textcoords='offset points',ha='center',fontsize=10,color=INK)
a1.annotate(f'{d.modeling_papers.iloc[0]:,}',(1990,d.modeling_papers.iloc[0]),xytext=(0,4),
    textcoords='offset points',ha='center',fontsize=10,color=INK)
a2.plot(d.year,d.share_pct,color=BLUE,lw=2.2,marker='o',ms=4)
a2.set_title('Share of all concrete publications',loc='left',fontsize=13,fontweight='bold')
a2.set_ylabel('Share (%)'); a2.set_ylim(0,12.5)
for y in (1990,2025):
    v=d.loc[d.year==y,'share_pct'].item()
    a2.annotate(f'{v:.1f}%',(y,v),xytext=(0,8),textcoords='offset points',ha='center',fontsize=10)
for a in (a1,a2):
    a.spines[['top','right']].set_visible(False)
    a.grid(axis='y',color='#e6e6e6',lw=0.8); a.set_axisbelow(True)
    a.set_xlabel('Publication year'); a.set_xlim(1988.8,2026.2)
fig.suptitle('Computational and numerical modeling of concrete, 1990–2025',
    x=0.01,ha='left',fontsize=15,fontweight='bold',y=0.985)
fig.text(0.01,0.01,'Source: OpenAlex, title+abstract search (concrete/cementitious terms AND modeling-method terms); '
    'articles, conference papers and reviews.\nTotal 1990–2025: 65,568 papers. Retrieved Dec 2026; precision not yet validated.',
    fontsize=8.5,color=INK2)
fig.tight_layout(rect=(0,0.07,1,1.0))
fig.subplots_adjust(top=0.86)
fig.savefig('plots/concrete_modeling_trend.png',dpi=300,facecolor='white')
