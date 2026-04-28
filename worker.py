from multiprocessing import Pool  # Import multiprocessing Pool for parallel execution
from mapper import mapper         # Import the mapper function


# Wrapper function for the mapper with fault tolerance
def fault_tolerance_mapper(chunk):
    try:
        # Print a message when processing a chunk
        print("[WORKER] mapping chunk 1...")

        # Run the mapper on the chunk
        return mapper(chunk)

    except Exception as e:
        # Catch and report mapper errors
        print(f"[WORKER ERROR] Mapper crashed: {e}")

        # Return None to indicate failure
        return None


# Run all mapper tasks in parallel
def run_mappers(chunks, workers=4, retries=3):
    results = []   # Store successful mapper results

    # Create a worker pool with the specified number of processes
    with Pool(workers) as p:
        # Distribute chunks across workers and run the mapper in parallel
        mapped = p.map(fault_tolerance_mapper, chunks)

    # Retry logic for failed mapper tasks
    for i, res in enumerate(mapped):
        attempt = 0   # Track retry attempts for this chunk

        # Retry if the mapper failed (returned None)
        while res is None and attempt < retries:
            print(f"[WORKER RETRY] chunk {i}, attempt {attempt+1}")

            # Retry processing the failed chunk
            res = fault_tolerance_mapper(chunks[i])

            # Increase retry counter
            attempt += 1

        # If the chunk still fails after all retries
        if res is None:
            raise Exception(f"Chunk {i} failed after retries")

        # Store the successful mapper result
        results.append(res)

    # Return all mapper outputs
    return results
