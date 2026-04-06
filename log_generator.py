import random
import datetime

file_path = "example.log"

size = int(input("Enter the size of the log file in Kb: "))
data = []


def random_http_date(start, end):
    delta = end - start
    random_seconds = random.randint(0, int(delta.total_seconds()))
    random_date = start + datetime.timedelta(seconds=random_seconds)

    return random_date.strftime("[%d/%b/%Y:%H:%M:%S +0000]")


methods = ["GET", "POST", "PUT", "DELETE", "PATCH"]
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
versions = ["HTTP/1.0", "HTTP/1.1", "HTTP/2.0"]


def random_request():
    method = random.choice(methods)
    path = random.choice(paths)
    version = random.choice(versions)
    return f'"{method} {path} {version}"'


domains = [
    "http://example.com",
    "http://mysite.org",
    "http://test.net",
    "http://blog.site"
]

paths = [
    "/",
    "/login",
    "/products",
    "/blog/web-server-logs",
    "/dashboard",
    "/api/users"
]


def random_referrer():
    return f'"{random.choice(domains)}{random.choice(paths)}"'


systems = [
    "Windows NT 10.0; Win64; x64",
    "X11; Linux x86_64",
    "Macintosh; Intel Mac OS X 10_15_7",
    "-"
]

browsers = [
    "Firefox/112.0",
    "Chrome/120.0.0.0",
    "Safari/605.1.15",
    "-"
]


def random_user_agent():
    system = random.choice(systems)
    browser = random.choice(browsers)

    return f'"Mozilla/5.0 ({system}) Gecko/20100101 {browser}"'


def generator():
    random_ip = f"{str(random.randint(0, 255))}.{str(random.randint(0, 255))}.{str(random.randint(0, 255))}.{str(random.randint(0, 255))}"
    random_date = random_http_date(datetime.datetime(2024, 1, 1),
                                   datetime.datetime(2026, 1, 1))
    random_req = random_request()
    random_code = str(random.choice([100, 101, 200, 201, 300, 301, 400, 401,
                                     403, 404, 405, 410, 429, 500, 502, 503, 504,
                                     418, 499, 521]))
    random_size = str(random.randint(1000, 6000))
    log_string = f"{random_ip} - - {random_date} {random_req} {random_code} {random_size} {random_referrer()} {random_user_agent()}"
    return log_string + "\n"


s = 0
while s <= size * 1024:
    line = generator()
    s += len(line.encode("utf-8"))
    data.append(line)

with open(file_path, "w") as f:
    for line in data:
        f.write(line)
