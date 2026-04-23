import random

CRASH_CONFIG = {'enabled': False, 'crash_on_chunk': None, 'crash_probability': 0.0, 'crash_count': 0}


def configure_faults(enabled=True, crash_on_chunk=None, crash_probability=0.0):
    global CRASH_CONFIG
    CRASH_CONFIG['enabled'] = enabled
    CRASH_CONFIG['crash_on_chunk'] = crash_on_chunk
    CRASH_CONFIG['crash_probability'] = crash_probability
    CRASH_CONFIG['crash_count'] = 0

def reducer(status, counts):
    global CRASH_CONFIG
    
    if status is None:
        return None
    
    if CRASH_CONFIG['enabled']:
        should_crash = False
        
        if CRASH_CONFIG['crash_on_status'] is not None:
            if status == CRASH_CONFIG['crash_on_status']:
                should_crash = True
        
        elif CRASH_CONFIG['crash_probability'] > 0:
            if random.random() < CRASH_CONFIG['crash_probability']:
                should_crash = True
        
        if should_crash:
            CRASH_CONFIG['crash_count'] += 1
            raise Exception(f"REDUCER CRASH: Failed to reduce status code {status}")

    total = 0
    for count in counts:
        if isinstance(count, (int, float)):
            total += count
    
    return status, total

def reducers(groups):
    result = {}
    
    for status, counts in groups.items():
        reduced = reducer(status, counts)
        if reduced is None:
            continue
        
        key, total = reduced
        result[key] = total
    
    return result