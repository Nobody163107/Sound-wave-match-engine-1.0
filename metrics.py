import os
from pathlib import Path

import librosa
import numpy as np
import soundfile as sf

from src.config import TARGET_SAMPLING_RATE
from src.database import get_db_conn, init_db
from src.fingerprint import generate_hash, get_2d_peaks
from src.preprocess import standardize_audio
from src.spectrogram import create_spectrogram
from src.search import identify_song


def human_size(num_bytes):
    units = ["B", "KB", "MB", "GB"]
    value = float(num_bytes)
    for unit in units:
        if value < 1024.0:
            return f"{value:.1f} {unit}"
        value /= 1024.0
    return f"{value:.1f} TB"


def human_time(seconds):
    return f"{seconds:.2f} s"


def collect_file_info(filepath: Path):
    info = sf.info(str(filepath))
    return {
        "path": str(filepath),
        "size_bytes": filepath.stat().st_size,
        "size_human": human_size(filepath.stat().st_size),
        "original_sr": info.samplerate,
        "original_channels": info.channels,
        "duration": info.duration,
        "frames": info.frames,
    }


def collect_raw_metrics(raw_path: Path):
    data = collect_file_info(raw_path)
    signal, sr = standardize_audio(str(raw_path))
    frequencies, times, spectro = create_spectrogram(signal)
    freq_idx, time_idx = get_2d_peaks(spectro)
    hashes = generate_hash(times, frequencies, time_idx, freq_idx)

    original_points = data["frames"] * data["original_channels"]
    downsampled_points = len(signal)
    points_ratio = downsampled_points / original_points if original_points else 0.0
    total_spectrogram_points = spectro.size
    peak_ratio = len(time_idx) / total_spectrogram_points if total_spectrogram_points else 0.0
    hash_ratio = len(hashes) / total_spectrogram_points if total_spectrogram_points else 0.0

    return {
        **data,
        "loaded_sr": sr,
        "resampled_samples": downsampled_points,
        "original_data_points": original_points,
        "data_reduction_ratio": 1.0 - points_ratio,
        "spectrogram_shape": spectro.shape,
        "spectrogram_points": total_spectrogram_points,
        "peak_count": len(time_idx),
        "hash_count": len(hashes),
        "peak_to_spectrogram_ratio": peak_ratio,
        "hash_to_spectrogram_ratio": hash_ratio,
    }


def collect_db_summary():
    conn = get_db_conn()
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM songs")
    songs_count = cursor.fetchone()[0]
    cursor.execute("SELECT COUNT(*) FROM fingerprints")
    fingerprint_count = cursor.fetchone()[0]
    cursor.execute("SELECT id, title, artist, file_path FROM songs")
    songs = cursor.fetchall()
    cursor.close()
    conn.close()
    return songs_count, fingerprint_count, songs


def collect_song_fingerprint_counts():
    conn = get_db_conn()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT songs.id, songs.title, songs.artist, songs.file_path, COUNT(fingerprints.hash) FROM songs LEFT JOIN fingerprints ON songs.id = fingerprints.song_id GROUP BY songs.id"
    )
    results = cursor.fetchall()
    cursor.close()
    conn.close()
    return results


def identify_queries(query_paths):
    results = []
    for query_path in query_paths:
        print(f"\nIdentifying query file: {query_path}")
        top_match = identify_song(str(query_path))
        results.append(
            {
                "query_path": str(query_path),
                "query_filename": query_path.name,
                "top_match": top_match,
            }
        )
    return results


def write_report(report_path: Path, raw_metrics, db_summary, song_fingerprint_counts, query_results):
    lines = []
    lines.append("# SoundWave Matching Engine Metrics")
    lines.append("")
    lines.append("## Dataset and Database Overview")
    lines.append("")
    lines.append(f"- Root path: `{Path.cwd()}`")
    lines.append(f"- Target sampling rate: `{TARGET_SAMPLING_RATE} Hz`")
    lines.append(f"- Database songs: `{db_summary[0]}`")
    lines.append(f"- Database fingerprint rows: `{db_summary[1]}`")
    lines.append("")
    lines.append("## Raw Audio Sample Metrics")
    lines.append("")
    lines.append("| File | Duration | Original SR | Channels | Size | Resampled samples | Spectrogram shape | Peaks | Hashes | Data reduction | Peak density | Hash density |")
    lines.append("|---|---|---|---|---|---|---|---|---|---|---|---|")
    for data in raw_metrics:
        lines.append(
            "| {} | {} | {} | {} | {} | {} | {} | {} | {} | {} | {} |".format(
                data["path"].split(os.sep)[-1],
                human_time(data["duration"]),
                data["original_sr"],
                data["original_channels"],
                data["size_human"],
                f"{data['resampled_samples']:,}",
                f"{data['spectrogram_shape'][0]}×{data['spectrogram_shape'][1]}",
                f"{data['peak_count']:,}",
                f"{data['hash_count']:,}",
                f"{data['data_reduction_ratio']*100:.1f}%",
                f"{data['peak_to_spectrogram_ratio']*100:.3f}%",
                f"{data['hash_to_spectrogram_ratio']*100:.3f}%",
            )
        )
    lines.append("")
    lines.append("## Database Song Fingerprint Counts")
    lines.append("")
    lines.append("| Song ID | Title | Artist | Stored fingerprints | File path |")
    lines.append("|---|---|---|---|---|")
    for song_id, title, artist, file_path, count in song_fingerprint_counts:
        lines.append(
            f"| {song_id} | {title} | {artist} | {count:,} | {Path(file_path).name} |"
        )
    lines.append("")
    lines.append("## Query Identification Results")
    lines.append("")
    lines.append("| Query file | Top match result | Top score | Notes |")
    lines.append("|---|---|---|---|")
    for result in query_results:
        if result["top_match"] is None:
            match_desc = "No match found"
            score = "0"
        else:
            score = str(result["top_match"][1])
            match_desc = f"Song ID {result['top_match'][0]}"
        lines.append(
            f"| {result['query_filename']} | {match_desc} | {score} | `{result['query_path']}` |"
        )
    lines.append("")
    lines.append("## Notes")
    lines.append("")
    lines.append("- The pipeline uses 22.05 kHz resampling and mono conversion for preprocessing.")
    lines.append("- Spectrograms are generated with a 4096-sample Hamming window and 1024-sample hop size.")
    lines.append("- Peak detection is applied with a 15×15 neighbourhood filter and amplitude suppression.")
    lines.append("- Hash generation uses at most 5 anchor pairs per peak and a delta time window of 1–10 frames.")
    lines.append("")
    report_path.write_text("\n".join(lines), encoding="utf-8")
    print(f"Report written to {report_path}")


def main():
    root = Path.cwd()
    raw_dir = root / "data" / "raw"
    query_dir = root / "data" / "queries"

    if not raw_dir.exists() or not query_dir.exists():
        raise FileNotFoundError("Cannot find data/raw or data/queries directories.")

    print("Initializing the database and collecting baseline metrics...")
    init_db()
    db_summary = collect_db_summary()
    song_fingerprint_counts = collect_song_fingerprint_counts()

    raw_metrics = []
    for raw_file in sorted(raw_dir.glob("*.mp3")):
        print(f"\nCollecting metrics for raw sample: {raw_file.name}")
        raw_metrics.append(collect_raw_metrics(raw_file))

    query_paths = sorted(query_dir.glob("*.mp3"))
    query_results = identify_queries(query_paths)

    report_path = root / "metrics.md"
    write_report(report_path, raw_metrics, db_summary, song_fingerprint_counts, query_results)


if __name__ == "__main__":
    main()
