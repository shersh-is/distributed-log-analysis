# CLI Interface

import argparse              # Used for parsing command-line arguments
from master import run_job   # Import the main job execution function


# Main entry point for the CLI program
def main():
    # Create an argument parser for handling CLI inputs
    parser = argparse.ArgumentParser(
        prog="ccodes",   # Program name shown in help messages
        description="Mini MapReduce Framework for Counting Status Codes from HTTP Logs"
    )

    # Required argument: input log file path
    parser.add_argument(
        "--input",
        required=True,
        help="Path to log file"
    )

    # Optional argument: number of worker processes (default = 4)
    parser.add_argument(
        "--workers",
        type=int,
        default=4
    )

    # Optional argument: number of log lines per chunk (default = 100)
    parser.add_argument(
        "--chunk-size",
        type=int,
        default=100
    )

    # Optional argument: number of retry attempts if a worker fails (default = 3)
    parser.add_argument(
        "--retries",
        type=int,
        default=3
    )

    # Parse all command-line arguments into the args object
    args = parser.parse_args()

    # Run the MapReduce job with the provided arguments
    result = run_job(
        input_file=args.input,        # Path to the input log file
        workers=args.workers,         # Number of worker processes
        chunk_size=args.chunk_size,   # Number of lines per chunk
        retries=args.retries          # Retry attempts on failure
    )

    # Print a heading before showing results
    print("Status Code | Count")

    # Sort results by count (highest first) and print them
    # result.items() gives (status_code, count)
    # key=lambda x: x[1] sorts by count
    # reverse=True makes it descending order
    for k, v in sorted(result.items(), key=lambda x: x[1], reverse=True):
        print(k, v)   # Print status code and its count


# Run main() only if this file is executed directly
# Prevents execution if imported as a module
if __name__ == "__main__":
    main()