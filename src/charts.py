"""Charts for the hostel review, drawn from the report files."""
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import pandas as pd

REPORTS = Path('reports/hostel')
OUT = Path('reports/charts')
SOURCE = 'Source: hostel complaints, July to September 2025'
MARK, GREY = '#b5452c', '#8f979f'


def finish(fig):
    fig.text(0.01, 0.01, SOURCE, fontsize=8)
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    return fig


def category_chart(categories):
    c = categories.sort_values('median_hours', ascending=False)
    fig, ax = plt.subplots(figsize=(9, 5))
    ax.bar_label(ax.bar(c['category'], c['median_hours'], color=[MARK] + [GREY] * (len(c) - 1)), fmt='%.1f')
    ax.axhline(48, color='#333333', linestyle='--', label='48 hours')
    ax.set_title(f"{c['category'].iloc[0]} complaints take {c['median_hours'].iloc[0]:.0f} hours, the slowest of all")
    ax.set_xlabel('Category')
    ax.set_ylabel('Median time to close (hours)')
    ax.legend()
    return finish(fig)


def block_chart(blocks):
    b = blocks.sort_values('complaints_per_100', ascending=False)
    fig, ax = plt.subplots(figsize=(9, 5))
    ax.bar_label(ax.bar(b['block_name'], b['complaints_per_100'], color=[MARK] + [GREY] * (len(b) - 1)), fmt='%.1f')
    ax.set_title(f"{b['block_name'].iloc[0]} has the most complaints for its size")
    ax.set_xlabel('Block')
    ax.set_ylabel('Complaints per 100 students')
    ax.tick_params(axis='x', rotation=20)
    return finish(fig)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    category_chart(pd.read_csv(REPORTS / 'by_category.csv')).savefig(OUT / 'hours_by_category.png', dpi=120)
    block_chart(pd.read_csv(REPORTS / 'by_block.csv')).savefig(OUT / 'complaints_by_block.png', dpi=120)
    print(f'Charts saved in {OUT}')


if __name__ == '__main__':
    main()
