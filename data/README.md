# Data README

Read this file before analysing `data/raw/spotify_tracks.csv` or generating recommendations. It records what the columns mean, how rows differ from tracks, which values are uncertain, and which duplicate rules the project uses.

All counts below were computed from the raw file by `src/01_data_readme_checks.py` and saved in `results/01_data_readme_checks.csv`. The raw file was read only; nothing in `data/raw/` was changed.

## 1. Dataset overview

| Item | Value |
|---|---|
| File | `data/raw/spotify_tracks.csv` |
| SHA-256 | `B202FA49909B2D5CEF71A04B1D21243CFEB36414535F2CA9272AA646721177BD` |
| Shape | 114,000 rows × 21 columns (20 data columns + 1 unnamed index column) |
| Unique `track_id` values | 89,741 |
| Extra rows repeating an existing `track_id` | 24,259 |
| Maximum rows for one `track_id` | 9 |
| Genres | 114, exactly 1,000 rows each |
| Source | Kaggle dataset `maharshipandya/-spotify-tracks-dataset` (created 2022-10-22); mirrored on Hugging Face as `maharshipandya/spotify-tracks-dataset` (uploaded 2023-06-14) |
| Collection method | Spotify Web API and Python, per the provided dataset README |
| License | **Unresolved.** Kaggle metadata: "Database: Open Database, Contents: © Original Authors" (Kaggle's ODbL 1.0 option). Hugging Face card: `license: bsd`. No licence text, copyright notice, or LICENSE file is supplied in either place. |
| Collection date | Kaggle dataset created 2022-10-22; Hugging Face upload 2023-06-14 |

### What a row represents

A row is a **track–genre association**: one Spotify recording listed under one catalogue genre. It is not necessarily a unique track. The same recording can appear in several genre rows, and the same song can appear under more than one `track_id`.

Each of the 114 genres has exactly 1,000 rows. That balance looks deliberate, so the file should not be treated as a random or representative sample of Spotify or of listeners.

### Rows versus unique tracks

| Concept | Identifier | Count | Meaning |
|---|---|---:|---|
| Raw row | `Unnamed: 0` | 114,000 | One track–genre association |
| Unique recording | `track_id` | 89,741 | One Spotify track ID |
| Title + primary-artist group | normalized title + primary artist | 74,088 in the clean catalogue | Selection grouping; distinct versions may remain separate |

The clean catalogue uses the project's documented steps: drop the one row with missing title, artist, and album; keep one row per `track_id`; keep `explicit == False`. That leaves **82,036 tracks** forming **74,088 distinct normalized title + primary artist groups**. The 82,036 figure is a track count. The 74,088 figure is a grouping count for selection, not a final count of playlist entries: under the rule in section 3.4, distinct versions are kept.

### How the data supports this project

The dataset supports:

- **Seed lookup** by title, artist, album, duration, and `track_id`.
- **Similarity ranking** using measured audio features such as energy, acousticness, valence, and tempo.
- **Catalogue checks** for duplicate recordings and missing values.

It does **not** contain lyrics, language labels, audio files or previews, listening history, skips, saves, or your personal ratings. Audio-feature similarity can describe how tracks relate musically. It cannot establish that you will enjoy a track.

## 2. Data dictionary

`Definition status` distinguishes what the provided dataset README confirms from what is inferred from column names or observed values. Counts and ranges in this table describe the raw 114,000-row file.

| Column | Type | Meaning | Unit / scale / coding | Observed range | Missing | Definition status | Limitations / cautions |
|---|---|---|---|---:|---|---|---|
| `Unnamed: 0` | integer | Original CSV row index | Integer row number | 0–113,999 | 0 | Observed in file; not in source README | Not a musical feature. Unique and sequential. Exact duplicate rows are only detectable after excluding it. |
| `track_id` | string | Spotify track identifier | Alphanumeric ID | 89,741 unique values | 0 | Confirmed by source README | Not unique in the raw file: 24,259 extra rows. The same ID can appear under several genres. Use it as the exact recording identifier. |
| `artists` | string | Performer credits | Semicolon-separated text | Not numeric | 1 | Confirmed by source README (separator is `;`) | Multiple artists share one field. The first credit is treated as the primary artist. One row has no artist. |
| `album_name` | string | Album or release title | Text | Not numeric | 1 | Confirmed by source README | Compilation albums can repeat the same recording. Not a reliable recording identifier on its own. One missing value. |
| `track_name` | string | Track title | Text | Not numeric | 1 | Confirmed by source README | Titles repeat across live, remastered, and compilation versions. Use with artist, album, duration, and `track_id`. One missing value. |
| `popularity` | integer | Platform popularity score | 0–100; higher is more popular | 0–100 | 0 | Confirmed by source README; local conflicts observed | Calculated from total plays and recency, per the README. Duplicate tracks are rated independently. 720 track IDs have conflicting values. 16,020 rows are 0. Not a musical feature; use only as a secondary tie-breaker. |
| `duration_ms` | integer | Track duration | Milliseconds | 0–5,237,295 ms (0–87.29 min) | 0 | Confirmed by source README | One row is 0 ms and is the incomplete metadata row. 16 rows exceed one hour. Long durations may be mixes or compilations. |
| `explicit` | boolean | Explicit-content flag | `False` / `True` | `False`: 104,253; `True`: 9,747 | 0 | Confirmed by source README | `False` means no explicit lyrics **or unknown**, per the README. “Clean” means “not flagged explicit”, not a guarantee about lyrics. |
| `danceability` | float | Algorithmic estimate of suitability for dancing | 0–1; higher is more danceable | 0.000–0.985 | 0 | Confirmed by source README | Algorithmic estimate, not a direct measurement. 157 exact zeros may be valid or unknown. |
| `energy` | float | Algorithmic estimate of intensity and activity | 0–1; higher is more energetic | 0.000–1.000 | 0 | Confirmed by source README | Not the same as loudness, tempo, or emotion. One exact zero. |
| `key` | integer | Estimated pitch class | 0–11; standard mapping 0 = C, 1 = C♯/D♭, …, 11 = B | 0–11 | 0 | Confirmed by source README; local file differs | README says `-1` if no key was detected. The local file has **no `-1` values**, so “no key detected” may be coded differently or absent. Key detection can be ambiguous. Not a mood measure. |
| `loudness` | float | Overall loudness | Decibels (dB) | −49.531 to 4.532 dB | 0 | Confirmed by source README | 90 rows are above 0 dB, which is unusual and may reflect mastering or measurement differences. Not perceived loudness. |
| `mode` | integer | Modality | 0 = minor, 1 = major | 0: 41,319; 1: 72,681 | 0 | Confirmed by source README | Major/minor does not determine emotion. Detection can be ambiguous. |
| `speechiness` | float | Estimate of spoken-word content | 0–1; above 0.66 likely mostly spoken, 0.33–0.66 may mix music and speech, below 0.33 mostly music | 0.000–0.965 | 0 | Confirmed by source README | Not a lyrics or language measure. Rap and spoken word can score high. 157 exact zeros. |
| `acousticness` | float | Confidence that the track is acoustic | 0–1; higher is more confident | 0.000–0.996 | 0 | Confirmed by source README | Not proof that acoustic instruments are present. Production choices can mislead. 39 exact zeros. |
| `instrumentalness` | float | Likelihood that the track contains no vocals | 0–1; higher suggests fewer vocals | 0.000–1.000 | 0 | Confirmed by source README | “Ooh” and “aah” sounds count as instrumental, per the README. High values do not prove there are no vocals. 38,763 exact zeros. |
| `liveness` | float | Estimate of live-performance presence | 0–1; above 0.8 suggests live | 0.000–1.000 | 0 | Confirmed by source README | Not a reliable live-versus-studio indicator. Two exact zeros. |
| `valence` | float | Estimate of musical positivity | 0–1; higher sounds more positive | 0.000–0.995 | 0 | Confirmed by source README | Not a direct measure of your emotion, the lyrics, or cultural meaning. 176 exact zeros. |
| `tempo` | float | Estimated tempo | Beats per minute (BPM) | 0–243.372 BPM | 0 | Confirmed by source README | 157 exact zeros likely mean unknown. Tempo can be half-time or double-time. Not a mood measure. |
| `time_signature` | integer | Estimated beats per bar | README documents 3–7 (`3/4` to `7/4`); local values are 0, 1, 3, 4, 5 | 0: 163; 1: 973; 3: 9,195; 4: 101,843; 5: 1,826 | 0 | Confirmed by source README; local values outside documented range | 0 and 1 are outside the documented 3–7 range and are likely unknown or erroneous. No 2, 6, or 7 values appear. |
| `track_genre` | string | Catalogue genre label | 114 categories; exactly 1,000 rows each | Categorical | 0 | Confirmed as a genre label; local count differs | README describes 125 genres; the local file has 114. A track can have several genres (16,299 tracks; maximum 9). Labels may be broad or misleading. The labelling method is unknown. |

## 3. Data-quality findings

These findings are reported, not automatically corrected. No rows were deleted or values changed while producing this README. Unless stated otherwise, counts in this section describe the raw 114,000-row file, before the clean-only filter.

### 3.1 Rows are not unique tracks

- 114,000 rows, but only 89,741 unique `track_id` values.
- 24,259 rows repeat an existing track ID.
- 16,299 tracks appear in more than one genre; the maximum is 9 genres.
- Every one of the 114 genres has exactly 1,000 rows.

### 3.2 Exact duplicate rows

- When `Unnamed: 0` is excluded, **450 rows are exact duplicates** of another row on every remaining column.
- They belong to **444 duplicate groups**; some groups contain three identical rows.
- The 894 rows in those groups collapse to 444 unique rows. The 450 figure is the number of extra rows beyond the first in each group.
- These duplicates are redundant, not conflicting. They were not deleted. Any removal needs a documented rule.

### 3.3 Conflicting values for the same `track_id`

- Audio features and track-level metadata (title, artist, album, duration, explicit) agree across duplicate track IDs.
- `popularity` conflicts for **720 track IDs**. Values sometimes differ by a few points; sometimes 0 appears next to a positive score.
- `track_genre` differs for 16,299 track IDs, which is expected because genre is the row-level association.
- No track ID has conflicting title, artist, album, duration, explicit flag, key, or audio-feature values.

The README explains that duplicate tracks, such as the same track from a single and an album, are rated independently for popularity. The 720 conflicts are therefore consistent with the documentation, not automatically a data error. Whether popularity is also measured within genre is **not documented** and remains uncertain.

### 3.4 Same song, different `track_id`

- 4,906 normalized title + primary-artist groups contain more than one `track_id`; these groups cover 22,218 rows, 13,670 unique track IDs, and 8,764 extra track IDs.
- **2,329 groups** have identical duration and identical audio features across their IDs. These look like duplicate catalogue entries.
- **2,577 groups** differ in duration or at least one audio feature. These look like distinct versions, such as live, remastered, or alternate recordings.
- Album name alone does not decide whether two IDs are the same recording: compilation duplicates can have identical features, while remasters can differ.
- The data cannot reliably distinguish every case. Treat the split as a working rule, not a proven fact.

**Project rule for recordings and songs:**

1. Same `track_id` = same recording. Multiple genre rows are not different tracks.
2. Different `track_id`, same normalized title + primary artist, and identical duration + all audio features = **duplicate entry**. Treat it as the same song for playlist-level selection.
3. Different `track_id`, but different duration or any audio feature = **distinct version**. Keep it in the catalogue. Ask the user whether both versions should be eligible in one playlist.
4. Do not use album name alone to collapse or separate recordings.
5. Do not treat popularity as a common scale across duplicate entries. If a value is needed, record which row was used. The project uses the maximum observed value only as a secondary tie-breaker.

Because distinct versions are kept, the 74,088 title + primary-artist groups are a selection grouping, not a final count of distinct recordings or playlist entries.

### 3.5 Missing values

- `artists`: 1 missing.
- `album_name`: 1 missing.
- `track_name`: 1 missing.
- All other columns: 0 missing.
- All three missing values are on the same row: index 65,900, `track_id` `1kR4gIb7nGxHPI3D2ifs59`, genre `k-pop`, duration 0 ms, popularity 0.

This row cannot be identified or explained from its metadata. The project drops it in the clean catalogue and logs the row-count change.

### 3.6 Unusual values

| Finding | Count | Interpretation |
|---|---:|---|
| `duration_ms == 0` | 1 | The incomplete metadata row |
| `duration_ms > 3,600,000` | 16 | Tracks longer than one hour; maximum 87.29 minutes |
| `tempo == 0` | 157 | Likely unknown, not a real tempo of 0 BPM |
| `time_signature == 0` | 163 | Outside the documented 3–7 range; likely unknown or erroneous |
| `time_signature == 1` | 973 | Outside the documented 3–7 range; unusual for popular music |
| `loudness > 0` | 90 | Unusual positive dB values; maximum 4.532 dB |
| `popularity == 0` | 16,020 | May mean low popularity or missing measurement; not explained by the README |
| `popularity == 100` | 2 | Maximum score |
| `danceability == 0` | 157 | May be genuine or unknown |
| `energy == 0` | 1 | May be genuine |
| `speechiness == 0` | 157 | May be genuine or unknown |
| `acousticness == 0` | 39 | May be genuine |
| `instrumentalness == 0` | 38,763 | Very common; not necessarily an error |
| `liveness == 0` | 2 | May be genuine |
| `valence == 0` | 176 | May be genuine or unknown |

Exact zeros are not automatically missing values. The README does not define how unknowns are coded, so zeros in tempo, time signature, and other features should be treated as uncertain rather than silently imputed.

## 4. Guidance for the playlist agent

### 4.1 Identifying recordings

- Use `track_id` as the exact recording identifier.
- Use title, artist, album, and duration to disambiguate candidate matches.
- The same title + primary artist can have several `track_id`s. Show the alternatives and ask which recording the user means.
- The same `track_id` can appear in several genre rows. That is not a different recording.
- If a seed song is absent, say so. Do not silently substitute a different song.
- Do not treat a compilation duplicate as a new song unless the user confirms it is a different recording.
- Apply the duplicate/version rule in section 3.4. Do not collapse versions that differ in duration or audio features.

### 4.2 Handling ambiguous song names

- Search on normalized title and primary artist, then inspect album, duration, and `track_id`.
- If several candidates remain, present them with title, artist, album, duration, and genre. Ask the user to choose.
- If the user supplies a `track_id`, use it as the primary match and still show the metadata for confirmation.
- Record the chosen `track_id` in the session log so later steps use the same recording.
- Never invent a `track_id`, duration, or feature value to resolve an ambiguity.

### 4.3 Interpreting audio features

- The audio features are algorithmic estimates from Spotify, not direct measurements of sound or experience.
- Standardize features before computing distances. Do not compare BPM directly with 0–1 features.
- Use relative statements: “energy is above the seed average”, not “this song is objectively energetic”.
- Keep measured claims and interpretive claims separate. “Valence is 0.31” is measured; “restrained” is an interpretation.
- Do not infer lyrics, language, artist identity, cultural context, or the exact emotion a listener will feel from these features.
- Genre is a catalogue label, not ground truth. Popularity is a platform score, not a musical property.
- Treat `duration_ms == 0`, `tempo == 0`, and `time_signature == 0` as unknown unless the user confirms otherwise.
- Do not impute missing or zero values silently. State the treatment and log it.

### 4.4 Musical similarity versus personal enjoyment

Audio-feature similarity can support statements such as “this track is close to the seeds in energy and acousticness.” It cannot guarantee that you will enjoy the track.

- Your ratings measure **usefulness**.
- Feature checks and duplicate checks measure **reliability**.
- A song you dislike is not automatically an agent error.
- A fabricated track, an incorrect feature claim, or an ignored instruction is an error even if you like the song.
- Do not describe a recommendation as a good fit for your taste unless your ratings support that claim.

## 5. Source and uncertainties

### 5.1 Source and licence evidence

The earliest public source I can identify is the Kaggle dataset `maharshipandya/-spotify-tracks-dataset` (`https://www.kaggle.com/datasets/maharshipandya/-spotify-tracks-dataset`), created 2022-10-22, 20,118,244 bytes. The Hugging Face repository `maharshipandya/spotify-tracks-dataset` (`https://huggingface.co/datasets/maharshipandya/spotify-tracks-dataset`) is a 2023-06-14 re-upload. It contains only `.gitattributes`, `README.md`, and `dataset.csv`; it has no `LICENSE` file. The local `data/raw/spotify_tracks.csv` has the same SHA-256 as the Hugging Face `dataset.csv`, so the local file is byte-identical to that copy.

The licence evidence is inconsistent:

- Kaggle metadata records the licence as **"Database: Open Database, Contents: © Original Authors"**. Kaggle's CLI documentation maps that label to **ODbL-1.0** (Open Data Commons Open Database License). ODbL covers database rights, not the contents; the label separately marks the contents as © the original authors.
- The Hugging Face dataset card contains only the YAML tag `license: bsd`. It supplies no BSD text, no copyright holder, no year, and no `LICENSE` file. The uploader is a third-party account, so the tag is not authoritative for the original data.
- Neither source supplies a licence text or notice that explicitly names the CSV or grants redistribution of its contents.

The dataset README does describe the collection method and columns:

- The data was collected and cleaned using Spotify's Web API and Python.
- Column definitions for `track_id`, `artists`, `album_name`, `track_name`, `popularity`, `duration_ms`, `explicit`, and all audio features.
- `artists` uses `;` to separate multiple artists.
- `popularity` is 0–100, based mostly on total plays and recency.
- Duplicate tracks, such as the same track from a single and an album, are rated independently for popularity.
- `explicit == False` means no explicit lyrics **or unknown**.
- `key` uses standard pitch-class notation and is `-1` if no key was detected.
- `time_signature` is documented as 3–7.
- `track_genre` is a genre label.

The dataset README does **not** state a collection date. Kaggle records a creation date of 2022-10-22, but that is the upload date, not necessarily the date the data was collected.

**Redistribution status: unresolved.** ODbL may permit conveying the database with attribution, notice, and share-alike conditions, but it does not by itself license the contents, which the Kaggle label marks as © the original authors. Spotify-derived metadata and audio features may also carry separate terms. Do not publish the raw CSV until the rights holder or the course confirms redistribution. A private repository is not a rights clearance.

### 5.2 Observed differences in the local file

| Item | Provided README | Local `spotify_tracks.csv` |
|---|---|---|
| Genre count | 125 genres | 114 genres, 1,000 rows each |
| `key` | `-1` if no key detected | No `-1` values; only 0–11 |
| `time_signature` | 3–7 | 0, 1, 3, 4, 5; 0 and 1 are outside the documented range |
| Popularity across duplicate tracks | Rated independently | 720 track IDs have differing values, consistent with independent ratings |
| Exact duplicate rows | Not discussed | 450 extra rows when the index is excluded |

The local file is byte-identical to the current Hugging Face `dataset.csv`, so this is a README/file mismatch, not evidence that the local file is a subset. The 125-versus-114 genre discrepancy is unexplained and should not be guessed away.

### 5.3 Inferred or uncertain

These are interpretations, not confirmed definitions:

- **Popularity within genre.** The README does not say popularity is measured within genre. The 720 conflicts are explained by independent ratings of duplicate tracks, but the within-genre idea remains an unverified hypothesis.
- **Meaning of zero values.** The README does not define how unknown tempo, time signature, or feature values are coded. Zeros are treated as uncertain.
- **Genre assignment.** The labelling method and whether labels reflect perceptual genre are unknown.
- **Duplicate versions.** Whether same-title/same-artist recordings with different IDs are true versions or duplicate catalogue entries cannot always be determined from the data.
- **Explicit flag completeness.** `False` can mean “unknown”, so the clean-only filter is not a guarantee of clean lyrics.
- **Collection date and file version.** Neither is stated in the provided README or encoded in the file.
- **Representativeness.** The equal 1,000-row genre counts suggest deliberate balancing, not a random sample.

## 6. Reproducing these numbers

From the project root:

```powershell
uv run python src/01_data_readme_checks.py
```

This writes `results/01_data_readme_checks.csv`, which contains every count quoted above. The earlier profile tables in `results/00_*.csv` come from `src/00_dataset_profile.py`.

The raw file is read-only. Cleaning, filtering, and duplicate handling must happen in code that writes to `data/derived/`, with row counts logged before and after each step.

## 7. Three quick checks

These commands can be run from the project root.

**Claim 1 — the file has 114,000 rows, 89,741 unique track IDs, and 24,259 extra rows.**

```powershell
uv run python -c "import pandas as pd; df=pd.read_csv('data/raw/spotify_tracks.csv'); print(len(df), df.track_id.nunique(), len(df)-df.track_id.nunique())"
```

Expected: `114000 89741 24259`

**Claim 2 — excluding the index column, 450 rows are exact duplicates.**

```powershell
uv run python -c "import pandas as pd; df=pd.read_csv('data/raw/spotify_tracks.csv'); print(df.drop(columns=['Unnamed: 0']).duplicated().sum())"
```

Expected: `450`

**Claim 3 — 720 track IDs have conflicting popularity values, while audio features agree.**

```powershell
uv run python -c "import pandas as pd; df=pd.read_csv('data/raw/spotify_tracks.csv'); g=df.groupby('track_id'); print('popularity', (g.popularity.nunique()>1).sum()); print('energy', (g.energy.nunique()>1).sum()); print('acousticness', (g.acousticness.nunique()>1).sum())"
```

Expected: `popularity 720`, `energy 0`, `acousticness 0`
