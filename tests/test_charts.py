import pandas as pd

from src.charts import block_chart, category_chart

ROWS = pd.DataFrame({'category': ['Wi-Fi', 'Water'], 'median_hours': [22.0, 81.0]})


def test_ac1_slowest_first_with_the_48_hour_line():
    ax = category_chart(ROWS).axes[0]
    assert [b.get_height() for b in ax.patches] == [81, 22] and list(ax.lines[0].get_ydata()) == [48, 48]


def test_ac2_blocks_highest_rate_first():
    rows = pd.DataFrame({'block_name': ['A', 'B'], 'complaints_per_100': [50.0, 120.0]})
    assert [b.get_height() for b in block_chart(rows).axes[0].patches] == [120, 50]
