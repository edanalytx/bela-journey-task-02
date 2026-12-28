"""Bring the office register and the hostel app into one clean complaint register."""
import json
from pathlib import Path

import pandas as pd

RAW = Path('data/raw')
OUT = Path('data/processed')
REPORT = Path('reports/data_quality.json')
APP_TIME = '%Y-%m-%d %H:%M'
REGISTER_TIME = '%d-%m-%Y %I:%M %p'
COLUMNS = ['complaint_no', 'source', 'raised_at', 'closed_at', 'block_code', 'block_name', 'category', 'hours_to_close']


def from_register(rows, blocks):
    """The register writes block names, so look up the code. An unknown name keeps a blank code."""
    code = blocks.set_index('block_name')['block_code']
    return pd.DataFrame({'complaint_no': rows['Complaint No'], 'source': 'Register',
                         'raised_at': pd.to_datetime(rows['Date'] + ' ' + rows['Time'], format=REGISTER_TIME),
                         'closed_at': pd.to_datetime(rows['Closed On'], format=REGISTER_TIME),
                         'block_code': rows['Block'].map(code), 'block_written': rows['Block'], 'category': rows['Type']})


def from_app(rows, categories):
    names = categories.set_index('category_code')['category']
    return pd.DataFrame({'complaint_no': rows['complaint_no'], 'source': 'App',
                         'raised_at': pd.to_datetime(rows['raised_at'], format=APP_TIME),
                         'closed_at': pd.to_datetime(rows['closed_at'], format=APP_TIME),
                         'block_code': rows['block_code'], 'block_written': rows['block_code'],
                         'category': rows['category_code'].map(names)})


def reasons(rows, blocks, categories):
    reason = pd.Series('', index=rows.index)
    reason[rows['closed_at'] < rows['raised_at']] = 'bad_times'
    reason[~rows['category'].isin(categories['category'])] = 'bad_category'
    reason[~rows['block_code'].isin(blocks['block_code'])] = 'unknown_block'
    return reason


def build(register, app, blocks, categories):
    both = pd.concat([from_register(register, blocks), from_app(app, categories)], ignore_index=True)
    once = both.drop_duplicates('complaint_no')
    reason = reasons(once, blocks, categories)
    rejected = once[reason != ''].assign(reason=reason[reason != ''])
    clean = once[reason == ''].merge(blocks[['block_code', 'block_name']], on='block_code', validate='many_to_one')
    clean['hours_to_close'] = ((clean['closed_at'] - clean['raised_at']).dt.total_seconds() / 3600).round(2)
    counts = {}
    for source in ('Register', 'App'):
        read, one, bad, kept = (int((t['source'] == source).sum()) for t in (both, once, rejected, clean))
        counts[source] = {'complaints_read': read, 'repeats_removed': read - one, 'rejected': bad, 'kept': kept}
    return clean[COLUMNS], rejected, counts


def main():
    exports = RAW / 'office_exports'
    clean, rejected, counts = build(pd.read_csv(exports / 'register.csv', dtype=str),
                                    pd.read_csv(exports / 'hostel_app.csv', dtype=str),
                                    pd.read_csv(RAW / 'blocks.csv'), pd.read_csv(exports / 'category_codes.csv'))
    OUT.mkdir(parents=True, exist_ok=True)
    clean.to_csv(OUT / 'complaints.csv', index=False, date_format=APP_TIME)
    rejected.to_csv(OUT / 'rejected_complaints.csv', index=False, date_format=APP_TIME)
    REPORT.write_text(json.dumps(counts, indent=2) + '\n', encoding='utf-8')
    print(counts, rejected['reason'].value_counts().to_dict())


if __name__ == '__main__':
    main()
