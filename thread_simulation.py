import threading
import time
import random
import csv

# ---------- CONFIGURATION ----------
NUM_RUNS = 2000  # How many simulation cycles to run
MAX_THREADS_PER_RUN = 6
MAX_RESOURCES_PER_RUN = 5

event_log = []

def log_event(run_id, thread_name, event, resource):
    timestamp = time.time()
    event_log.append((run_id, timestamp, thread_name, event, resource))

class Resource:
    def __init__(self, name):
        self.name = name
        self.lock = threading.Lock()

def thread_task(run_id, name, resources):
    # Each thread randomly picks 2 resources to work with
    needed = random.sample(resources, 2)
    res1, res2 = needed[0], needed[1]

    log_event(run_id, name, "REQUEST", res1.name)
    acquired_first = res1.lock.acquire(timeout=0.5) # Shorter timeout for faster data gen
    
    if not acquired_first:
        log_event(run_id, name, "FAILED_FIRST", res1.name)
        return

    log_event(run_id, name, "ACQUIRED", res1.name)
    time.sleep(random.uniform(0.01, 0.1)) # Fast simulation

    log_event(run_id, name, "REQUEST", res2.name)
    acquired_second = res2.lock.acquire(timeout=0.5)
    
    if not acquired_second:
        log_event(run_id, name, "WAITING", res2.name)
        res1.lock.release()
        log_event(run_id, name, "RELEASED", res1.name)
        return

    log_event(run_id, name, "ACQUIRED", res2.name)
    time.sleep(random.uniform(0.01, 0.1))
    
    res2.lock.release()
    res1.lock.release()
    log_event(run_id, name, "RELEASED", res2.name)
    log_event(run_id, name, "RELEASED", res1.name)

def run_simulation():
    for run_id in range(NUM_RUNS):
        num_res = random.randint(2, MAX_RESOURCES_PER_RUN)
        num_threads = random.randint(2, MAX_THREADS_PER_RUN)
        
        resources = [Resource(f"R{i}") for i in range(num_res)]
        threads = []

        for t_idx in range(num_threads):
            t = threading.Thread(target=thread_task, args=(run_id, f"T{t_idx}", resources))
            threads.append(t)
            t.start()

        for t in threads:
            t.join()
        
        if run_id % 10 == 0:
            print(f"Progress: {run_id}/{NUM_RUNS} runs complete...")

    with open("thread_logs.csv", "w", newline='') as f:
        writer = csv.writer(f)
        writer.writerow(["run_id", "timestamp", "thread", "event", "resource"])
        writer.writerows(event_log)
    print("Simulation finished. Logs saved to thread_logs.csv")

if __name__ == "__main__":
    run_simulation()