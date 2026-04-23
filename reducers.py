# from splitter import split_file
# from mapper import mapper
# from shuffle import shuffle

# для тестов

def reducer(status, counts):
    if status is None:
        return None

    total = 0
    for count in counts:
        if isinstance(count, (int, float)):
            total += count

    return status, total


def reducers(groups):
    result = {}

    for status, counts in groups.items():
        reduced = reducer(status, counts)
        if reduced is None:
            continue

        key, total = reduced
        result[key] = total

    return result




# if __name__ == "__main__":
#     all_pairs = []
#     chunks = split_file()
#
#     for chunk in chunks:
#         all_pairs.extend(mapper(chunk))
#
#     grouped = shuffle(all_pairs)
#     reduced = reducers(grouped)
#
#     for status, total in sorted(reduced.items()):
#         print(f"status: {status}, occurrences: {total}")