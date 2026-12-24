import pandas as pd, matplotlib.pyplot as plt, matplotlib.ticker as mt
d = pd.read_csv('concrete_modeling_counts.csv')
BLUE, INK, INK2 = '#257de0', '#191919', '#666666'
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':12,'text.color':INK,
    'axes.labelcolor':INK2,'xtick.color':INK2,'ytick.color':INK2,'axes.edgecolor':'#bbbbbb'})
fig,a=plt.subplots(figsize=(10,5.6))
a.bar(d.year,d.modeling_papers,color=BLUE,width=0.8)
for i in (0,-1):
    y,v=d.year.iloc[i],d.modeling_papers.iloc[i]
    a.annotate(f'{v:,}',(y,v),xytext=(0,4),textcoords='offset points',ha='center',fontsize=11,color=INK)
a.yaxis.set_major_formatter(mt.StrMethodFormatter('{x:,.0f}'))
a.set_ylabel('Number of publications'); a.set_xlabel('Publication year')
a.set_xlim(1988.8,2026.2)
a.spines[['top','right']].set_visible(False)
a.grid(axis='y',color='#e6e6e6',lw=0.8); a.set_axisbelow(True)
fig.suptitle('Publications on computational and numerical modeling of concrete, 1990–2025',
    x=0.01,ha='left',fontsize=14,fontweight='bold')
fig.text(0.01,0.015,'Source: OpenAlex, title+abstract search (concrete/cementitious terms AND modeling-method terms);\n'
    'articles, conference papers and reviews. Total 1990–2025: 65,568 papers. Retrieved Dec 2026; precision not yet validated.',
    fontsize=8.5,color=INK2)
fig.tight_layout(rect=(0,0.07,1,1))
fig.savefig('plots/concrete_modeling_publications_per_year.png',dpi=300,facecolor='white')
