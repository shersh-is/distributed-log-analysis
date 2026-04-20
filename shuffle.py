# from splitter import split_file
# from mapper import mapper

def shuffle(all_pairs):
    groups = {}
    
    for status, count in all_pairs:
        if status is None:
            continue
            
        if status not in groups:
            groups[status] = []
        groups[status].append(count)
    
    return groups

# раскомментить все для тестирования 
# if __name__ == "__main__":
#     allpairs = []
#     sf = split_file()
    
#     for i, chunk in enumerate(sf):
#         mr = mapper(chunk)
#         print(mr)

#         allpairs.extend(mr)

#     sr = shuffle(allpairs)
#     for status, value in sr.items():
#         print(f"status: {status}, occurences: {value}")