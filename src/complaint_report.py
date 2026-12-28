"""Closing times by category, complaints per 100 students by block, and the old open complaints."""
from pathlib import Path

import pandas as pd

CLEAN = Path('data/processed/complaints.csv')
BLOCKS = Path('data/raw/blocks.csv')
OUT = Path('reports/hostel')
AS_OF = pd.Timestamp('2025-09-30')
OLD_DAYS = 7


def by_category(rows):
    g = rows.groupby('category')
    out = pd.DataFrame({'complaints': g.size(), 'still_open': g['closed_at'].apply(lambda c: c.isna().sum()),
                        'median_hours': g['hours_to_close'].median().round(1)})
    fast = rows[rows['hours_to_close'] <= 48].groupby('category').size().reindex(out.index, fill_value=0)
    out['closed_in_48h_pct'] = (100 * fast / g['closed_at'].count()).round(1)       # closed complaints only
    return out.reset_index()


def by_block(rows, blocks):
    n = rows.groupby('block_code').size().rename('complaints')
    out = blocks.merge(n, on='block_code', how='left').fillna({'complaints': 0}).astype({'complaints': int})
    out['complaints_per_100'] = (100 * out['complaints'] / out['students']).round(1)
    return out[['block_code', 'block_name', 'complaints', 'students', 'complaints_per_100']]


def old_open(rows):
    waiting = rows[rows['closed_at'].isna()].copy()
    waiting['days_open'] = (AS_OF - pd.to_datetime(waiting['raised_at']).dt.normalize()).dt.days
    waiting = waiting[waiting['days_open'] > OLD_DAYS].sort_values(['raised_at', 'complaint_no'])
    return waiting[['complaint_no', 'source', 'raised_at', 'block_code', 'block_name', 'category', 'days_open']]


def summary(categories, blocks, old):
    slow = categories.loc[categories['median_hours'].idxmax()]
    busy = blocks.loc[blocks['complaints_per_100'].idxmax()]
    return '\n'.join(['# Hostel complaints, July to September 2025', '',
                      f"- **Slowest category:** {slow['category']}, median {slow['median_hours']:.1f} hours to close.",
                      f"- **Highest rate:** {busy['block_name']}, {busy['complaints_per_100']:.1f} complaints per 100 students.",
                      f'- **Still waiting:** {len(old)} complaints are open for more than {OLD_DAYS} days.', ''])


def main():
    rows, blocks = pd.read_csv(CLEAN), pd.read_csv(BLOCKS)
    categories, rates, old = by_category(rows), by_block(rows, blocks), old_open(rows)
    OUT.mkdir(parents=True, exist_ok=True)
    for name, table in {'by_category': categories, 'by_block': rates, 'old_open_complaints': old}.items():
        table.to_csv(OUT / f'{name}.csv', index=False)
    text = summary(categories, rates, old)
    (OUT / 'summary.md').write_text(text, encoding='utf-8')
    print(text)


if __name__ == '__main__':
    main()
