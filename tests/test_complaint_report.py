"""Tests on 6 complaints worked out by hand."""
from pathlib import Path

import pandas as pd

from src.complaint_report import by_block, by_category, old_open, summary

TINY = pd.read_csv(Path(__file__).parent / 'fixtures' / 'clean.csv')
BLOCKS = pd.DataFrame({'block_code': ['B1', 'B2'], 'block_name': ['Ganga Block', 'Yamuna Block'], 'students': [100, 50]})


def test_ac1_category_numbers():
    row = by_category(TINY).set_index('category').loc['Water']
    assert (row['complaints'], row['still_open'], row['median_hours']) == (4, 1, 10.0)
    assert row['closed_in_48h_pct'] == 66.7       # 2 of the 3 closed, not of all 4


def test_ac2_rate_per_100_students():
    rows = pd.DataFrame({'block_code': ['B2'] * 180})
    big = BLOCKS.assign(students=[100, 150])
    assert by_block(rows, big).set_index('block_code').loc['B2', 'complaints_per_100'] == 120.0


def test_ac3_only_old_open_complaints():
    old = old_open(TINY)
    assert list(old['complaint_no']) == ['C4'] and list(old['days_open']) == [10]


def test_ac4_summary():
    text = summary(by_category(TINY), by_block(TINY, BLOCKS), old_open(TINY))
    assert 'Water, median 10.0 hours' in text and '1 complaints are open' in text
