from pathlib import Path
from pymmseqs.commands import easy_cluster

FASTA_PATH = Path("first_test.fasta")
OUTPUT_PREFIX = "cluster_output"
TMP_DIR = "tmp_mmseqs"

def run_local_clustering_test():
    print("Initializing isolated MMSeqs2 clustering test...")
    if not FASTA_PATH.exists():
        print(f"Error: Cannot find {FASTA_PATH}")
        return

    print("Executing pymmseqs.commands.easy_cluster pipeline...")
    try:
        # easy_cluster reads the FASTA file path directly, processes it,
        # and outputs results to a designated prefix and temporary workspace directory.
        cluster_results = easy_cluster(
            str(FASTA_PATH),
            OUTPUT_PREFIX,
            TMP_DIR,
            min_seq_id=0.5
        )
        
        print("Clustering call finished. Parsing output data structures...")
        
        # Using the library's native generator to convert binary output to Python objects
        cluster_generator = cluster_results.to_gen()
        
        print("\n--- Processed Clusters ---")
        for idx, cluster in enumerate(cluster_generator):
            representative = cluster.get("rep")
            members = cluster.get("members", [])
            print(f"Cluster {idx + 1}:")
            print(f"  Representative Sequence ID: {representative}")
            print(f"  Total Member Sequences in Cluster: {len(members)}")
            print(f"  Member IDs: {members}")
            
    except Exception as e:
        print(f"An error occurred during MMSeqs2 execution or parsing: {e}")

if __name__ == "__main__":
    run_local_clustering_test()