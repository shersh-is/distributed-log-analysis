from multiprocessing import Pool
from mapper import mapper

def fault_tolerance_mapper(chunk):
    try:
        print("[WORKER] mapping chunk 1...")
        return mapper(chunk)
    except Exception as e:
        print(f"[WORKER ERROR] Mapper crashed: {e}")
        return None


def run_mappers(chunks, workers=4, retries=3):
    results = []

    with Pool(workers) as p:
        mapped = p.map(fault_tolerance_mapper, chunks)

    # retry logic
    for i, res in enumerate(mapped):
        attempt = 0

        while res is None and attempt < retries:
            print(f"[WORKER RETRY] chunk {i}, attempt {attempt+1}")
            res = fault_tolerance_mapper(chunks[i])
            attempt += 1

        if res is None:
            raise Exception(f"Chunk {i} failed after retries")

        results.append(res)

    return results
