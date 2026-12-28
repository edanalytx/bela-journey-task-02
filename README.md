# Complaint review for college hostels

Combines the office register and the hostel app for July to September 2025.

## Run it

```bash
make setup
make data
make test
```

`make data` writes the clean complaints to `data/processed/complaints.csv`, the bad ones with a reason to `data/processed/rejected_complaints.csv` and the counts for each source to `reports/data_quality.json`.

`make describe` writes the complaint tables and a short summary to `reports/hostel/`.

## How to rebuild

Run `make data describe`. It makes the clean file, the tables in `reports/hostel/` and the charts in `reports/charts/` again. The note `reports/hostel_review.md` is written by hand from those numbers.
