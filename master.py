from splitter import split_file
from worker import run_mappers
from shuffle import shuffle
from reducer import reducers

def run_job(input_file, workers=4, chunk_size=100, retries=3):
    print("[MASTER] splitting...")
    chunks = split_file(input_file, chunk_size)

    mapped = run_mappers(chunks, workers, retries)

    merged = []
    for m in mapped:
        merged.extend(m)

    grouped = shuffle(merged)

    result = reducers(grouped, retries)

    return result
