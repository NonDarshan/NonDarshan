# Setup

## 1. Upload
Put everything from this folder into your `NonDarshan/NonDarshan` repo.
The `.github` folder is hidden on many computers. If it doesn't upload, use **Add file > Create new file**, name it `.github/workflows/stats.yml` and paste the contents in.

## 2. Stats
Open the **Actions** tab, pick **Update trainer stats**, then **Run workflow**. After that it runs every morning.

## Changing text
Edit `scripts/cards.py`, run `python3 scripts/cards.py`, and upload the `assets` folder. This resets the stats card, so run the stats workflow again.
