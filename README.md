# CCodes: Distributed Log Analysis Tool Using a Custom MapReduce Framework
## By Team 28

CCodes counts HTTP status codes (e.g., 200, 404) in web server logs. MapReduce from scratch, using Python stdlib only.

---

## Installation
1. `Code` &rarr; Download `.zip` file
2. Extract all files in one folder
3. In terminal (Linux or Windows Powershell): `cd <folder_path>`
4. Run `pip install -e .`
5. Additional Requirements: `setuptools>=56.0.0`

## Run ccodes
Run in terminal: `ccodes --input <path_to_the_.log_file>`\
Try out with example file: `ccodes --input example.log`

### Flags
`--workers` (default 4)\
`--chunk-size` (default 100)\
`--retries` (default 3)

## Example Output
First - status code, second - number of codes\
`200 9851`\
`404 5023`\
`500 489`

# Generate Test Web Server Log 
`python log_generator.py`

# Validation Tests
`python validation/basic_validation.py`\
`python validation/recovery.py`