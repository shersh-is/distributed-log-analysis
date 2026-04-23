#!/usr/bin/env python3
import os
import time
import sys
from splitter import split_file
from mapper import mapper
from shuffle import shuffle
from dnpteam28.reducers import reducers

class PerformanceTest:
    def __init__(self, log_dir="./example_logs"):
        self.log_dir = log_dir
        
    def get_log_files(self):
        log_files = []
        for i in range(7):
            filename = f"{i}.log"
            filepath = os.path.join(self.log_dir, filename)
            if os.path.exists(filepath):
                size = os.path.getsize(filepath)
                log_files.append((filepath, size, filename, i))
            else:
                print(f"{filename} not found")
        
        return log_files
    
    def run_mapreduce_chunk_size(self, filepath, chunk_size):
        start_time = time.time()

        split_start = time.time()
        chunks = split_file(filepath, chunk_size=chunk_size)
        split_time = time.time() - split_start
        
        map_start = time.time()
        all_pairs = []
        for chunk in chunks:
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
        
        return {
            'total_time': total_time,
            'split_time': split_time,
            'map_time': map_time,
            'shuffle_time': shuffle_time,
            'reduce_time': reduce_time,
            'num_chunks': len(chunks),
            'num_pairs': len(all_pairs),
            'num_statuses': len(reduced)
        }
    
    def test_increasing_file_sizes(self):
        print("\n\nincreasing file sizes")
        
        log_files = self.get_log_files()
        if not log_files:
            print("no log files found")
            return
            
        chunk_size = 100
        print ("\nfile    size(kb) chunks total time   map time  pairs")
        for filepath, size_bytes, filename, x in log_files:
            size_kb = size_bytes / 1024

            metrics = self.run_mapreduce_chunk_size(filepath, chunk_size)
            print(f"{filename}   {size_kb:.2f}   {metrics['num_chunks']:<3}    {metrics['total_time']:.5}   {metrics['map_time']:.5}   {metrics['num_pairs']}")
            
    
    def test_increasing_nodes(self):
        print("\n\n\nincreasing nodes")
        
        log_files = self.get_log_files()
        if not log_files:
            print("no log files found")
            return
        
        largest_file = log_files[-1][0]
        largest_filename = log_files[-1][2]
        largest_size_kb = log_files[-1][1]/ 1024
        
        with open(largest_file, 'r') as f:
            total_lines = sum(1 for i in f)
        
        print(f"\n{largest_filename} file with size {largest_size_kb:.2f}")
        print(f"\nchunk   nodes    total time   map time ")
        
        chunk_sizes = [500, 250, 100, 50, 25, 10, 5]
        
        for chunk_size in chunk_sizes:
            simulated_nodes = max(1, total_lines // chunk_size)
            
            metrics = self.run_mapreduce_chunk_size(largest_file, chunk_size)
            
            print(f"{chunk_size}     {simulated_nodes}       {metrics['total_time']:<.5f}      {metrics['map_time']:<.5f}")
            
            
    def run_all_tests(self):
        print("\nperformance")
        
        self.test_increasing_file_sizes()
        self.test_increasing_nodes()

if __name__ == "__main__":
    log_directory = "./example_logs"
    
    if len(sys.argv) > 1:
        log_directory = sys.argv[1]
    
    tester = PerformanceTest(log_directory)
    tester.run_all_tests()