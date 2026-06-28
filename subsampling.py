from pathlib import Path
from biotrainer.input_files.fasta import filter_FASTA, BiotrainerSequenceRecord

INPUT_FASTA = Path("uniref50.fasta")
OUTPUT_FASTA = Path("subsampled_ds.fasta")
TARGET_SEQUENCE_COUNT = 1000

def create_native_subsample():
    print(f"Reading master dataset using biotrainer filters: {INPUT_FASTA}")
    if not INPUT_FASTA.exists():
        print(f"Error: Cannot find {INPUT_FASTA} in this directory.")
        return

    # Keep a counter to limit how many records we save
    counter = 0

    def limit_sequences_filter(record: BiotrainerSequenceRecord) -> bool:
        nonlocal counter
        if counter < TARGET_SEQUENCE_COUNT:
            counter += 1
            return True  # Keep this sequence
        return False     # Drop everything after hitting our cap

    try:
        print(f"Extracting sequences...")
        # Hand off the logic entirely to biotrainer's native filter function
        n_kept, n_all = filter_FASTA(
            input_path=INPUT_FASTA,
            output_path=OUTPUT_FASTA,
            filter_function=limit_sequences_filter
        )
        
        print(f"Success! Created {OUTPUT_FASTA}")
        print(f"Saved {n_kept} sample records out of the stream context.")
        
    except Exception as e:
        print(f"An error occurred during framework execution: {e}")

if __name__ == "__main__":
    create_native_subsample()