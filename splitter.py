import os

def split_file(file_path="example.log", chunk_size = 100):
    chunks = []
    if not os.path.isfile(file_path):
        file_path = input("Enter full path of log file: ")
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
