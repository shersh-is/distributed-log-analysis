import os   # Provides functions for interacting with the operating system


# Split a log file into smaller chunks of lines
def split_file(file_path="example.log", chunk_size=100):
    chunks = []   # Store all file chunks

    # Check if the file exists
    if not os.path.isfile(file_path):
        # Ask the user for the correct file path if the file is missing
        file_path = input("[SPLITTER] Enter full path of log file: ")
    
    # Open the file for reading
    with open(file_path) as f:
        chunk = []   # Temporary storage for the current chunk

        # Read the file line by line
        for line in f:
            # Add each line to the current chunk
            chunk.append(line)

            # If the chunk reaches the desired size
            if len(chunk) >= chunk_size:
                # Save the chunk into the chunks list
                chunks.append(chunk)

                # Reset chunk for the next batch of lines
                chunk = []

        # After reading all lines, check if there are leftover lines
        if chunk:
            # Add the remaining lines as the last chunk
            chunks.append(chunk)

        # Return all chunks
        return chunks
    