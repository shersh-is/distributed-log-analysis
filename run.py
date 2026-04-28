from master import run_job

if __name__ == "__main__":
    result = run_job("example.log")

    for k, v in sorted(result.items(), key=lambda x: x[1], reverse=True):
        print(k, v)
