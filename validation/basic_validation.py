#!/usr/bin/env python3
import time
from splitter import split_file
from mapper import mapper
from mapper import parse_status
from shuffle import shuffle
from dnpteam28.reducers import reducers

class MapReduceValidator:
    def __init__(self, test_log_file):
        self.test_log_file = test_log_file
        self.expected_output = None
        self.actual_output = None
        
    def calculate_expected_output(self):
        STATUS_CODE_SEGMENT = 3
        STATUS_CODE_SIZE = 3
        expected = {}
        with open(self.test_log_file, 'r') as f:
            for line in f:
                parts = line.split('"')
                if len(parts) >= STATUS_CODE_SEGMENT:
                    after_request = parts[2].strip().split()
                    for token in after_request:
                        if token.isdigit() and len(token) == STATUS_CODE_SIZE:
                            status = int(token)
                            expected[status] = expected.get(status, 0) + 1
                            break
        self.expected_output = expected
        return expected
    
    def run_mapreduce_pipeline(self):
        chunks = split_file(self.test_log_file, chunk_size=2)
        all_pairs = []
        for i, chunk in enumerate(chunks):
            pairs = mapper(chunk)
            all_pairs.extend(pairs)
        
        grouped = shuffle(all_pairs)
        reduced = reducers(grouped)
        
        self.actual_output = reduced
        return reduced
    
    def compare_outputs(self):
        if self.expected_output is None:
            self.calculate_expected_output()
        if self.actual_output is None:
            self.run_mapreduce_pipeline()
        
        print("\nI/O consistency")
        
        all_statuses = set(self.expected_output.keys()) | set(self.actual_output.keys())
        
        matches = 0
        mismatches = []
        
        for status in sorted(all_statuses):
            expected_count = self.expected_output.get(status, 0)
            actual_count = self.actual_output.get(status, 0)
            
            if expected_count == actual_count:
                matches += 1
                print(f"status {status}; expected {expected_count}; actual={actual_count} matched")
            else:
                mismatches.append(status)
                print(f"status {status}; expected {expected_count}; actual={actual_count} mismathced")
        print(f"{matches}/{len(all_statuses)} match")
        
        if mismatches:
            print(f"failed with {mismatches}")
            return False
        else:
            print("validation passed")
            return True
    
    def test_consistency_across_runs(self):
        print("\n multiple runs")
        
        results = []
        for run in range(3): #adjust for number of runs
            print(f"run {run+1}")
            self.actual_output = None
            result = self.run_mapreduce_pipeline()
            results.append(result)
        
        first_result = results[0]
        consistent = all(r == first_result for r in results)
        
        if consistent:
            print(f"all runs produce same results")
        else:
            print(f"no consistency in multiple runs")
            for i in range(len(results)):
                print(f"run {i+1} result {results[i]}")

        return consistent
    
    def test_component_level(self):
        print("test components")
        
        print("\nparser")
        test_cases = [
            ('192.168.1.1 - - [01/Jan/2024:00:00:01] "GET / HTTP/1.1" 200 1000 "-" "-"', 200),
            ('"GET /test HTTP/1.1" 404', 404),
            ('invalid line', None)
        ]
        parser_passed = True
        for line, expected_status in test_cases:
            actual = parse_status(line)
            if actual == expected_status:
                print(f"status({line}) actual matched expected, actual {actual}")
            else:
                print(f"status({line}) actual {actual} did not match expected {expected_status}")
                parser_passed = False

        print("\nshuffle")
        test_pairs = [(200, 1), (404, 1), (200, 1), (500, 1), (404, 1)]
        shuffled = shuffle(test_pairs)
        expected_grouped = {200: [1, 1], 404: [1, 1], 500: [1]}
        
        shuffle_passed = True
        for status, expected_count in expected_grouped.items():
            actual_counts = shuffled.get(status, [])
            if actual_counts == expected_count:
                print(f"status {status} actual {actual_counts}")
            else:
                print(f"status {status} actual {actual_counts} expected {expected_count}")
                shuffle_passed = False
        
        print("\nreducer")
        test_groups = {200: [1, 1, 1], 404: [1, 1], 500: [1]}
        reduced = reducers(test_groups)
        expected_reduced = {200: 3, 404: 2, 500: 1}
        
        reducer_passed = True
        for status, expected_total in expected_reduced.items():
            actual_total = reduced.get(status, 0)
            if actual_total == expected_total:
                print(f"status {status} actual {actual_total}")
            else:
                print(f"status {status} actual {actual_total} expected {expected_total}")
                reducer_passed = False
        
        if parser_passed and shuffle_passed and reducer_passed:
            print("\npassed by component")
        else:
            print("\ndid not pass by-component validation")
        return (parser_passed and shuffle_passed and reducer_passed)
    
    def run_pipeline_time(self):
        start_time = time.time()
        
        chunks = split_file(self.test_log_file, chunk_size=2)
        all_pairs = []

        map_start = time.time()
        for i, chunk in enumerate(chunks):
            pairs = mapper(chunk)
            all_pairs.extend(pairs)
        map_time = time.time() - map_start
        
        shuffle_start = time.time()
        grouped = shuffle(all_pairs)
        shuffle_time = time.time() - shuffle_start
        
        reduce_start = time.time()
        reduced = reducers(grouped)
        reduce_time = time.time() - reduce_start
        
        total_time = time.time() - start_time
        
        print(f"\ntime")
        print(f"map {map_time:.20f}, shuffle {shuffle_time:.20f}, reduce {reduce_time:.20f}, total {total_time:.20f}")
        self.actual_output = reduced
        return reduced


def create_test_log_from_data():
    test_logs = [
        '63.103.97.90 - - [14/Aug/2024:18:53:18 +0000] "POST / HTTP/2.0" 503 3215 "http://blog.site/products" "Mozilla/5.0 (X11; Linux x86_64) Gecko/20100101 Firefox/112.0"\n',
        '112.29.13.66 - - [05/Dec/2025:00:23:44 +0000] "DELETE /api/users HTTP/1.1" 521 5897 "http://example.com/" "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Gecko/20100101 Safari/605.1.15"\n',
        '66.214.1.85 - - [13/Dec/2025:14:19:31 +0000] "GET /dashboard HTTP/1.1" 499 1713 "http://blog.site/dashboard" "Mozilla/5.0 (X11; Linux x86_64) Gecko/20100101 Safari/605.1.15"\n',
        '135.206.87.213 - - [31/Dec/2025:08:12:46 +0000] "GET /api/users HTTP/2.0" 101 5319 "http://mysite.org/login" "Mozilla/5.0 (X11; Linux x86_64) Gecko/20100101 -"\n',
        '19.246.89.189 - - [27/Jun/2025:21:12:51 +0000] "DELETE /blog/web-server-logs HTTP/1.0" 499 1576 "http://test.net/dashboard" "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Gecko/20100101 Safari/605.1.15"\n'
    ]#modify logs for further testing
    
    test_file = "validation_test.log"
    with open(test_file, 'w') as f:
        f.writelines(test_logs)
    return test_file


if __name__ == "__main__":
    
    test_file = create_test_log_from_data()
    validator = MapReduceValidator(test_file)
    expected = validator.calculate_expected_output()
    print(f"\nexpected output:")
    for status, count in sorted(expected.items()):
        print(f"{status} : {count}")
    actual = validator.run_mapreduce_pipeline()
    print("\nactual output")
    for status, count in sorted(actual.items()):
        print(f"{status} : {count}")

    validator.compare_outputs()
    validator.test_consistency_across_runs()
    validator.test_component_level()
    validator.run_pipeline_time()