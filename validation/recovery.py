import os
import pickle
import sys
from splitter import split_file
from shuffle import shuffle

import mapper_crash as mapper
import reducer_crash as reducer

class JobRecoverySystem:
    def __init__(self, log_file="example.log"):
        self.log_file = log_file
        self.checkpoint_dir = "checkpoints"
        os.makedirs(self.checkpoint_dir, exist_ok=True)
    
    def save_checkpoint(self, phase, completed_items, partial_data):
        checkpoint = {'phase': phase, 'completed_items': completed_items, 'partial_data': partial_data}
        filename = f"{self.checkpoint_dir}/{phase}_checkpoint.pkl"
        with open(filename, 'wb') as f:
            pickle.dump(checkpoint, f)
        print(f"saved {phase} checkpoint {len(completed_items)}")
    
    def load_checkpoint(self, phase):
        filename = f"{self.checkpoint_dir}/{phase}_checkpoint.pkl"
        if os.path.exists(filename):
            with open(filename, 'rb') as f:
                checkpoint = pickle.load(f)
            print(f"loaded {phase} checkpoint {len(checkpoint['completed_items'])}")
            return checkpoint
        return None
    
    def clear_checkpoints(self):
        for f in os.listdir(self.checkpoint_dir):
            os.remove(os.path.join(self.checkpoint_dir, f))
    
    def run_map_phase_with_recovery(self, chunks, crash_on_chunk=None):
        print("\nmap fault")
        
        checkpoint = self.load_checkpoint('map')
        if checkpoint:
            all_pairs = checkpoint['partial_data']
            completed_chunks = set(checkpoint['completed_items'])
            print(f"checkpoint {len(completed_chunks)} done")
        else:
            all_pairs = []
            completed_chunks = set()
        
        mapper.configure_faults(enabled=True, crash_on_chunk=crash_on_chunk)
        
        total_chunks = len(chunks)
        
        for i, chunk in enumerate(chunks):
            if i in completed_chunks:
                print(f"{i} already completed")
                continue
            
            try:
                print(f"processing {i}")
                pairs = mapper.mapper(chunk, chunk_id=i)
                all_pairs.extend(pairs)
                completed_chunks.add(i)
                
                self.save_checkpoint('map', list(completed_chunks), all_pairs)
                
            except Exception as e:
                print(f"crash {e}")
                print(f"failed at {i}, checkpoint")
                raise
        
        self.clear_checkpoints()
        print(f"done, {len(all_pairs)} pairs")
        return all_pairs
    
    def run_reduce_phase_with_recovery(self, groups, crash_on_status=None, original_groups=None):
        print("\nreduce fault")
        final_results = {}
        max_retries = 3
        completed_statuses = set()
        
        checkpoint = self.load_checkpoint('reduce')
        if checkpoint:
            final_results = checkpoint['partial_data']
            completed_statuses = set(checkpoint['completed_items'])
            print(f"checkpoint {len(completed_statuses)} statuses done")
        
        reducer.configure_faults(enabled=True, crash_on_status=crash_on_status)
        failed_statuses = []

        for status, counts in groups.items():
            if status in completed_statuses:
                print(f"status {status} already completed")
                continue
                
            retry_count = 0
            success = False
            
            while retry_count < max_retries and not success:
                try:
                    print(f"processing status {status} (attempt {retry_count + 1})")
                    key, total = reducer.reducer(status, counts)
                    final_results[key] = total
                    completed_statuses.add(status)
                    success = True
                    print(f"status {status} complete {total}")
                    self.save_checkpoint('reduce', list(completed_statuses), final_results)
                    
                except Exception as e:
                    retry_count += 1
                    print(f"crash: {e}")
                    if retry_count < max_retries:
                        print(f"retrying status {status} (attempt {retry_count + 1})")
                    else:
                        print(f"status {status} failed after {max_retries} attempts, moving to next")
                        failed_statuses.append(status)

        if failed_statuses:
            print(f"\n{len(failed_statuses)} failed statuses (recovery)")
            reducer.configure_faults(enabled=False)
            
            for status in failed_statuses:
                if status in completed_statuses:
                    continue
                try:
                    counts = groups.get(status, [])
                    print(f"processing failed status {status}")
                    key, total = reducer.reducer(status, counts)
                    final_results[key] = total
                    completed_statuses.add(status)
                    print(f"status {status} recovered {total}")
                    self.save_checkpoint('reduce', list(completed_statuses), final_results)
                except Exception as e:
                    print(f"status {status} still failing: {e}")
        
        
        self.clear_checkpoints()
        print(f"reduce complete: {len(final_results)} status codes processed")
        return final_results
    
    def run_job_with_recovery(self, crash_scenario=None):
        print(f"\n\nscenario: {crash_scenario}")
        
        chunks = split_file(self.log_file, chunk_size=50)
        
        crash_on_chunk = None
        crash_on_status = None
        
        if crash_scenario == 'mapper_crash':
            crash_on_chunk = 1 if len(chunks) > 1 else 0
        elif crash_scenario == 'reducer_crash':
            crash_on_status = 404
        elif crash_scenario == 'both':
            crash_on_chunk = 1 if len(chunks) > 1 else 0
            crash_on_status = 404
        
        try:
            all_pairs = self.run_map_phase_with_recovery(chunks, crash_on_chunk)
        except Exception as e:
            print(f"\nmap failed {e}, recovery")
            mapper.configure_faults(enabled=False)
            for f in os.listdir(self.checkpoint_dir):
                if f.startswith('map_'):
                    os.remove(os.path.join(self.checkpoint_dir, f))
            all_pairs = self.run_map_phase_with_recovery(chunks, crash_on_chunk=None)
        
        groups = shuffle(all_pairs)
        print(f"{len(groups)} status code groups after shuffle")
        original_groups = groups.copy()
        final_results = self.run_reduce_phase_with_recovery(groups, crash_on_status, original_groups)
        
        return final_results

def get_expected_results(log_file):
    expected = {}
    with open(log_file, 'r') as f:
        for line in f:
            parts = line.split('"')
            if len(parts) >= 3:
                after_request = parts[2].strip().split()
                for token in after_request:
                    if token.isdigit() and len(token) == 3:
                        status = int(token)
                        expected[status] = expected.get(status, 0) + 1
                        break
    return expected

def compare_results(expected, actual, scenario):
    print(f"\n\nvalidation {scenario}")
    
    all_statuses = set(expected.keys()) | set(actual.keys())
    match = True
    
    for status in sorted(all_statuses):
        exp = expected.get(status, 0)
        act = actual.get(status, 0)
        if exp == act:
            print(f"status {status} : {exp} matches {act} count")
        else:
            print(f"fail Status {status} : {exp} does not match {act} count")
            match = False
    
    if match:
        print(f"\nrecovery successful")
    else:
        print(f"\nrecovery incomplete")
    
    return match

if __name__ == "__main__":
    log_file = "example.log"
    
    if not os.path.exists(log_file):
        print(f"{log_file} not found")
        sys.exit(1)
    
    expected = get_expected_results(log_file)
    print(f"\nexpected:")
    for status, count in sorted(expected.items()):
        print(f"{status}: {count}")
    
    recovery = JobRecoverySystem(log_file)
    results_normal = recovery.run_job_with_recovery(crash_scenario=None)
    compare_results(expected, results_normal, "no crashes")
    results_mapper = recovery.run_job_with_recovery(crash_scenario='mapper_crash')
    compare_results(expected, results_mapper, "mapper crash recovery")
    results_reducer = recovery.run_job_with_recovery(crash_scenario='reducer_crash')
    compare_results(expected, results_reducer, "reducer crash recovery")
    results_both = recovery.run_job_with_recovery(crash_scenario='both')
    compare_results(expected, results_both, "full crash recovery")