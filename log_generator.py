import random       # Used for generating random values (IPs, methods, status codes, etc.)
import datetime     # Used for generating random timestamps

file_path = "example.log"   # Output log file name

# Ask the user how large the log file should be (in kilobytes)
size = int(input("Enter the size of the log file in Kb: "))

# Store generated log lines before writing them to file
data = []


# Generate a random HTTP-style timestamp between two dates
def random_http_date(start, end):
    delta = end - start   # Calculate the total time range between start and end
    
    # Pick a random number of seconds within that range
    random_seconds = random.randint(0, int(delta.total_seconds()))
    
    # Add random seconds to the start date to create a random datetime
    random_date = start + datetime.timedelta(seconds=random_seconds)

    # Format the datetime into Apache log format
    return random_date.strftime("[%d/%b/%Y:%H:%M:%S +0000]")


# Possible HTTP request methods
methods = ["GET", "POST", "PUT", "DELETE", "PATCH"]

# Possible URL paths for requests
paths = [
    "/",
    "/index.html",
    "/blog/web-server-logs",
    "/api/users",
    "/products",
    "/login",
    "/images/logo.png",
    "robots.txt"
]

# Possible HTTP protocol versions
versions = ["HTTP/1.0", "HTTP/1.1", "HTTP/2.0"]


# Generate a random HTTP request string
def random_request():
    method = random.choice(methods)    # Pick a random HTTP method
    path = random.choice(paths)        # Pick a random path
    version = random.choice(versions)  # Pick a random HTTP version
    
    # Return formatted request line
    return f'"{method} {path} {version}"'


# Possible referrer domains
domains = [
    "http://example.com",
    "http://mysite.org",
    "http://test.net",
    "http://blog.site"
]

# Possible referrer paths
paths = [
    "/",
    "/login",
    "/products",
    "/blog/web-server-logs",
    "/dashboard",
    "/api/users"
]


# Generate a random referrer URL
def random_referrer():
    # Combine a random domain and random path
    return f'"{random.choice(domains)}{random.choice(paths)}"'


# Possible operating systems for user-agent strings
systems = [
    "Windows NT 10.0; Win64; x64",
    "X11; Linux x86_64",
    "Macintosh; Intel Mac OS X 10_15_7",
    "-"
]

# Possible browsers for user-agent strings
browsers = [
    "Firefox/112.0",
    "Chrome/120.0.0.0",
    "Safari/605.1.15",
    "-"
]


# Generate a random user-agent string
def random_user_agent():
    system = random.choice(systems)    # Pick a random operating system
    browser = random.choice(browsers)  # Pick a random browser

    # Return a browser user-agent string
    return f'"Mozilla/5.0 ({system}) Gecko/20100101 {browser}"'


# Generate a complete random log entry
def generator():
    # Generate a random IPv4 address
    random_ip = (
        f"{str(random.randint(0, 255))}."
        f"{str(random.randint(0, 255))}."
        f"{str(random.randint(0, 255))}."
        f"{str(random.randint(0, 255))}"
    )

    # Generate a random date between Jan 1, 2024 and Jan 1, 2026
    random_date = random_http_date(
        datetime.datetime(2024, 1, 1),
        datetime.datetime(2026, 1, 1)
    )

    # Generate a random HTTP request
    random_req = random_request()

    # Pick a random HTTP response status code
    random_code = str(random.choice([
        100, 101, 200, 201, 300, 301,
        400, 401, 403, 404, 405, 410,
        429, 500, 502, 503, 504, 418,
        499, 521
    ]))

    # Generate a random response size in bytes
    random_size = str(random.randint(1000, 6000))

    # Construct a full log entry in common log format + referrer + user-agent
    log_string = (
        f"{random_ip} - - {random_date} "
        f"{random_req} {random_code} {random_size} "
        f"{random_referrer()} {random_user_agent()}"
    )

    # Return the log line with a newline character
    return log_string + "\n"


# Track current generated file size in bytes
s = 0

# Keep generating log entries until the desired file size is reached
while s <= size * 1024:
    line = generator()                    # Generate one log line
    s += len(line.encode("utf-8"))       # Count its size in bytes
    data.append(line)                    # Store it in memory

# Write all generated log lines to the output file
with open(file_path, "w") as f:
    for line in data:
        f.write(line)                    # Write each log entry into the file