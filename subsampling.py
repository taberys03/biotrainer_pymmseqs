from pathlib import Path

INPUT_FASTA = Path("uniref50.fasta")
OUTPUT_FASTA = Path("subsampled_ds.fasta")
TARGET_SEQUENCE_COUNT = 1000
MAX_SEQUENCE_LENGTH = 1000  # Discards huge outliers like Titin to protect RAM

def create_fast_stream_subsample():
    print(f"Direct streaming from: {INPUT_FASTA}")
    if not INPUT_FASTA.exists():
        print(f"Error: Cannot find {INPUT_FASTA}. Verify the file name.")
        return

    records_written = 0
    current_sequence_lines = []
    current_header = None

    print(f"Instantly extracting the first {TARGET_SEQUENCE_COUNT} standard-length sequences...")
    
    try:
        with open(INPUT_FASTA, "r") as infile, open(OUTPUT_FASTA, "w") as outfile:
            for line in infile:
                line = line.strip()
                if not line:
                    continue
                
                if line.startswith(">"):
                    # If we have a sequence buffered, check its length before writing
                    if current_header and current_sequence_lines:
                        sequence_string = "".join(current_sequence_lines)
                        
                        # HERE IS THE CHECK: Only save standard length proteins
                        if len(sequence_string) <= MAX_SEQUENCE_LENGTH:
                            outfile.write(f"{current_header}\n{sequence_string}\n")
                            records_written += 1
                            if records_written >= TARGET_SEQUENCE_COUNT:
                                break
                    
                    current_header = line
                    current_sequence_lines = []
                else:
                    if current_header:
                        current_sequence_lines.append(line)
            
            # Catch the final sequence if the loop finishes early
            if records_written < TARGET_SEQUENCE_COUNT and current_header and current_sequence_lines:
                sequence_string = "".join(current_sequence_lines)
                if len(sequence_string) <= MAX_SEQUENCE_LENGTH:
                    outfile.write(f"{current_header}\n{sequence_string}\n")
                    records_written += 1

        print(f"Success! Generated {OUTPUT_FASTA} containing exactly {records_written} safe sequences.")
        
    except Exception as e:
        print(f"An error occurred while streaming the file: {e}")

if __name__ == "__main__":
    create_fast_stream_subsample()