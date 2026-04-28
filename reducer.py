# Reducer function: combines all counts for a given status code
def reducer(status, counts):
    # If the status code is invalid, return None
    if status is None:
        return None

    total = 0   # Variable to store the sum of counts

    # Iterate through all count values for this status code
    for count in counts:
        # Ensure the count is a number (int or float)
        if isinstance(count, (int, float)):
            # Add the count to the running total
            total += count

    # Return the final reduced result as (status_code, total_count)
    return status, total


# Safe wrapper around reducer to handle exceptions gracefully
def safe_reducer(status, counts):
    try:
        # Attempt to reduce the counts
        return reducer(status, counts)

    except Exception as e:
        # Print an error message if reduction fails
        print(f"[REDUCER ERROR] Reducer failed for {status}")
        return None


# Run reducers for all grouped status codes
def reducers(groups, retries=3):
    result = {}   # Store final reduced results

    # Iterate through each grouped status code and its list of counts
    for status, counts in groups.items():

        attempt = 0      # Track retry attempts
        reduced = None   # Store reducer output

        # Retry reducing until success or max retries reached
        while reduced is None and attempt < retries:
            reduced = safe_reducer(status, counts)
            attempt += 1

        # If all retry attempts fail, stop execution with an error
        if reduced is None:
            raise Exception(f"Reducer failed for {status}")

        # Unpack the reducer output
        key, total = reduced

        # Save the final total count for this status code
        result[key] = total

    # Return the complete reduced results dictionary
    return result
