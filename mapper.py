# Process a chunk of log lines and create (status_code, 1) pairs
def mapper(chunk):
    pairs = []   # Store the extracted status code pairs

    # Iterate through each log line in the chunk
    for line in chunk:
        # Extract the HTTP status code from the log line
        status = parse_status(line)

        # Only add valid status codes
        if status is not None:
            # Create a key-value pair: (status_code, 1)
            pairs.append((status, 1))

    # Return all generated pairs
    return pairs


# Extract the HTTP status code from a single log line
def parse_status(line):
    # Split the log line by double quotes (")
    # This separates the request section from the rest of the log entry
    parts = line.split('"')

    # If the log line does not have the expected structure, return None
    if len(parts) < 3:
        return None
    
    # The status code usually appears after the request section
    # Example:
    # IP - - [date] "GET / HTTP/1.1" 200 1234 "referrer" "user-agent"
    # parts[2] contains: ' 200 1234 ...'
    after_request = parts[2].strip().split()

    # Search through the parts after the request
    for part in after_request:
        # Check if the part is numeric and exactly 3 digits
        # HTTP status codes are typically 3 digits (e.g. 200, 404, 500)
        if part.isdigit() and len(part) == 3:
            return int(part)   # Return the status code as an integer

    # If no valid status code is found, return None
    return None
