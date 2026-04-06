def split_file(file_path, chunk_size = 100):
    chunks = []
    data = open(file_path, "r").readlines()
    chunk = []
    for line in data:
        chunk.append(line)
        if len(chunk) >= chunk_size:
            chunks.append(chunk)
            chunk = []
    if chunk:
        chunks.append(chunk)
    return chunks

# file = "example.log"
