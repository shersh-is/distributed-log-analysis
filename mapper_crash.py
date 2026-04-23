import random

CRASH_CONFIG = {
    'enabled': False,
    'crash_on_chunk': None,
    'crash_probability': 0.0,
    'crash_count': 0
}

def configure_faults(enabled=True, crash_on_chunk=None, crash_probability=0.0):
    global CRASH_CONFIG
    CRASH_CONFIG['enabled'] = enabled
    CRASH_CONFIG['crash_on_chunk'] = crash_on_chunk
    CRASH_CONFIG['crash_probability'] = crash_probability
    CRASH_CONFIG['crash_count'] = 0

def parse_status(line):
    parts = line.split('"')
    if len(parts) < 3:
        return None
    
    after_request = parts[2].strip().split()
    for part in after_request:
        if part.isdigit() and len(part) == 3:
            return int(part)
    return None

def mapper(chunk, chunk_id=None):
    global CRASH_CONFIG
    
    if CRASH_CONFIG['enabled']:
        should_crash = False
        
        if CRASH_CONFIG['crash_on_chunk'] is not None:
            if chunk_id == CRASH_CONFIG['crash_on_chunk']:
                should_crash = True
        
        elif CRASH_CONFIG['crash_probability'] > 0:
            if random.random() < CRASH_CONFIG['crash_probability']:
                should_crash = True
        
        if should_crash:
            CRASH_CONFIG['crash_count'] += 1
            raise Exception(f"MAPPER CRASH: Chunk {chunk_id} failed during processing")
    
    pairs = []
    for line in chunk:
        status = parse_status(line)
        if status is not None:
            pairs.append((status, 1))
    return pairs