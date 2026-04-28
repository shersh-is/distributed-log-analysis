# Shuffle phase: group all values by their key (status code)
def shuffle(all_pairs):
    # Dictionary to store grouped values
    # Format: {status_code: [count1, count2, ...]}
    groups = {}
    
    # Iterate through all (status, count) pairs from mappers
    for status, count in all_pairs:
        
        # Skip invalid status codes
        if status is None:
            continue
        
        # If this status code is not yet in the dictionary,
        # create a new empty list for it
        if status not in groups:
            groups[status] = []

        # Add the count to the list for this status code
        groups[status].append(count)
    
    # Return grouped data for the reduce phase
    return groups
