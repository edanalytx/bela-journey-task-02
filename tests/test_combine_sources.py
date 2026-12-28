"""One test for each point, on tiny files worked out by hand."""
from pathlib import Path

import pandas as pd

from src.combine_sources import build

F = Path(__file__).parent / 'fixtures'
CLEAN, REJECTED, COUNTS = build(*(pd.read_csv(F / f'{f}.csv', dtype=str)
                                  for f in ('register', 'hostel_app', 'blocks', 'category_codes')))


def test_ac1_register_row_in_the_common_format():
    row = CLEAN.set_index('complaint_no').loc['R1']
    assert (row['raised_at'], row['block_code'], row['hours_to_close']) == (pd.Timestamp('2025-08-05 21:00'), 'B1', 36.5)


def test_ac1_an_open_complaint_has_blank_hours():
    assert pd.isna(CLEAN.set_index('complaint_no').loc['A1', 'hours_to_close'])


def test_ac2_bad_complaints_have_a_reason():
    assert REJECTED.set_index('complaint_no')['reason'].to_dict() == {
        'R2': 'unknown_block', 'R3': 'bad_category', 'R4': 'bad_times', 'A2': 'unknown_block', 'A3': 'bad_category'}


def test_ac3_a_repeat_is_kept_once():
    assert (CLEAN['complaint_no'] == 'R1').sum() == 1 and COUNTS['Register']['repeats_removed'] == 1


def test_ac4_counts_add_up_for_each_source():
    for c in COUNTS.values():
        assert c['complaints_read'] == c['repeats_removed'] + c['rejected'] + c['kept']
