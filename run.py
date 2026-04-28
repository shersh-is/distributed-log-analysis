# Import the main MapReduce job runner
from master import run_job


# Run this block only when the file is executed directly
# (not when imported as a module)
if __name__ == "__main__":
    
    # Execute the MapReduce job using the log file "example.log"
    # This will split, map, shuffle, and reduce the log data
    result = run_job("example.log")

    # Sort the results by count (highest first)
    # result.items() returns (status_code, count) pairs
    # key=lambda x: x[1] sorts by the count value
    # reverse=True makes the sort descending
    print("Status Code | Count")
    for k, v in sorted(result.items(), key=lambda x: x[1], reverse=True):

        # Print each status code and its total occurrence count
        print(k, v)
