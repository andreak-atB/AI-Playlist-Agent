# Raw data

`spotify_tracks.csv` is **not included** in this repository. Its redistribution status is unresolved; see `data/README.md` for the source and licence evidence.

## How to obtain the file

The local file is byte-identical to the Hugging Face mirror:

- Source: `https://huggingface.co/datasets/maharshipandya/spotify-tracks-dataset`
- File: `dataset.csv`
- Save it as: `data/raw/spotify_tracks.csv`

The original Kaggle source is:

- `https://www.kaggle.com/datasets/maharshipandya/-spotify-tracks-dataset`

## Verify the download

```powershell
uv run python -c "import hashlib; print(hashlib.sha256(open('data/raw/spotify_tracks.csv','rb').read()).hexdigest().upper())"
```

Expected SHA-256:

```text
B202FA49909B2D5CEF71A04B1D21243CFEB36414535F2CA9272AA646721177BD
```

Expected shape: 114,000 rows × 21 columns (20 data columns plus an unnamed index column).

Do not redistribute the raw file until permission is confirmed.
