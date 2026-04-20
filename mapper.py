# from splitter import split_file 
# раскомментить для тестирования

def mapper(chunk):
    pairs = []
    for line in chunk:
        status = parse_status(line)
        if status is not None:
            pairs.append((status, 1))
    return pairs

def parse_status(line):
    parts = line.split('"')
    if len(parts) < 3:
        return None
    
    after_request = parts[2].strip().split()
    for part in after_request:
        if part.isdigit() and len(part) == 3:
            return int(part)
    return None

# if __name__ == "__main__":
#     sf = split_file() 
#     for i, chunk in enumerate(sf):
#         mr = mapper(chunk)
#         print(mr)