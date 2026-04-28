# Import helper modules for each MapReduce phase
from splitter import split_file     # Splits the input file into chunks
from worker import run_mappers      # Runs mapper functions on chunks
from shuffle import shuffle         # Groups intermediate key-value pairs
from reducer import reducers        # Reduces grouped data into final results


# Main function to execute the full MapReduce workflow
def run_job(input_file, workers=4, chunk_size=100, retries=3):
    # Step 1: Split the input log file into smaller chunks
    print("[MASTER] splitting...")
    chunks = split_file(input_file, chunk_size)

    # Step 2: Run mapper processes on each chunk
    # workers = number of parallel workers
    # retries = retry failed tasks
    mapped = run_mappers(chunks, workers, retries)

    # Step 3: Merge all mapper outputs into one list
    # Each mapper returns a list of (key, value) pairs
    merged = []

    # Iterate through each mapper result
    for m in mapped:
        # Add all pairs from this mapper into the merged list
        merged.extend(m)

    # Step 4: Shuffle phase
    # Group values by key (e.g., all status codes together)
    grouped = shuffle(merged)

    # Step 5: Reduce phase
    # Aggregate grouped data into final counts/results
    result = reducers(grouped, retries)

    # Return the final processed result
    return result
