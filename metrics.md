# SoundWave Matching Engine Metrics

## Dataset and Database Overview

- Root path: `/mnt/c/Users/Praneeth Tadi/Documents/Coding/Machine Learning/ML Projects/Sound-wave-match-engine`
- Target sampling rate: `22050 Hz`
- Database songs: `7`
- Database fingerprint rows: `90580`

## Raw Audio Sample Metrics

| File | Duration | Original SR | Channels | Size | Resampled samples | Spectrogram shape | Peaks | Hashes | Data reduction | Peak density | Hash density |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Boney M - Rasputin (Lyrics) - 7clouds.mp3 | 220.80 s | 48000 | 2 | 8.4 MB | 4,868,640 | 2049×4751 | 3,335 | 15,305 | 77.0% | 0.034% |
| Grateful2.mp3 | 203.23 s | 44100 | 2 | 7.8 MB | 4,023,360 | 2049×3926 | 6,351 | 31,059 | 77.6% | 0.079% |
| Lydia Night - Headshot (From Super Strike) - Lydia Night.mp3 | 136.32 s | 48000 | 2 | 5.2 MB | 3,005,856 | 2049×2932 | 3,783 | 18,183 | 77.0% | 0.063% |
| Shape of You Lyrical Video  Ed Sheeran  Lyrics Video HD - Lyric Horizon.mp3 | 263.72 s | 48000 | 2 | 10.1 MB | 5,814,850 | 2049×5675 | 5,487 | 25,875 | 77.0% | 0.047% |
| Tesher - Jalebi Baby (Original Version) (Official Lyric Video) - Tesher.mp3 | 190.08 s | 48000 | 2 | 7.3 MB | 4,191,264 | 2049×4090 | 3,815 | 18,004 | 77.0% | 0.046% |
| sample-20s.mp3 | 19.97 s | 44100 | 2 | 313.1 KB | 440,448 | 2049×427 | 261 | 1,090 | 75.0% | 0.030% |

## Database Song Fingerprint Counts

| Song ID | Title | Artist | Stored fingerprints | File path |
|---|---|---|---|---|
| 1 | sample-20s | Test artist, Mango | 34 | sample-20s.mp3 |
| 2 | Grateful | unknown | 100 | Grateful.mp3 |
| 3 | Grateful2 | unknown | 31,059 | Grateful2.mp3 |
| 4 | Barbaad - The Rish, Jubin Nautiyal - www.dhunming.com | unknown | 16,780 | Barbaad - The Rish, Jubin Nautiyal - www.dhunming.com.m4a |
| 5 | Evarevaro - Vishal Mishra - www.dhunming.com | unknown | 10,243 | Evarevaro - Vishal Mishra - www.dhunming.com.m4a |
| 6 | Thanu Vethikina - Satya Yamini - www.dhunming.com | unknown | 16,904 | Thanu Vethikina - Satya Yamini - www.dhunming.com.m4a |
| 7 | Tum Ho Toh - Vishal Mishra, Hansika Pareek, Raj Shekhar - www.dhunming.com (1) | unknown | 15,460 | Tum Ho Toh - Vishal Mishra, Hansika Pareek, Raj Shekhar - www.dhunming.com (1).m4a |

## Query Identification Results

| Query file | Top match result | Top score | Notes |
|---|---|---|---|
| Grateful_query.mp3 | Song ID 3 | 1491 | `/mnt/c/Users/Praneeth Tadi/Documents/Coding/Machine Learning/ML Projects/Sound-wave-match-engine/data/queries/Grateful_query.mp3` |
| Grateful_query_2.mp3 | Song ID 3 | 2251 | `/mnt/c/Users/Praneeth Tadi/Documents/Coding/Machine Learning/ML Projects/Sound-wave-match-engine/data/queries/Grateful_query_2.mp3` |
| New_Recording.mp3 | Song ID 3 | 204 | `/mnt/c/Users/Praneeth Tadi/Documents/Coding/Machine Learning/ML Projects/Sound-wave-match-engine/data/queries/New_Recording.mp3` |

## Notes

- The pipeline uses 22.05 kHz resampling and mono conversion for preprocessing.
- Spectrograms are generated with a 4096-sample Hamming window and 1024-sample hop size.
- Peak detection is applied with a 15×15 neighbourhood filter and amplitude suppression.
- Hash generation uses at most 5 anchor pairs per peak and a delta time window of 1–10 frames.
