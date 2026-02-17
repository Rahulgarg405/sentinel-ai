import threading
import time
import random

# ---------- GLOBAL LOG ----------
event_log = []

def log_event(thread_name, event, resource):
    timestamp = time.time()
    entry = (timestamp, thread_name, event, resource)
    event_log.append(entry)
    print(f"{timestamp:.2f} | {thread_name} | {event} | {resource}")

# ---------- RESOURCE CLASS ----------
class Resource:
    def __init__(self, name):
        self.name = name
        self.lock = threading.Lock()
        self.owner = None

# ---------- THREAD TASK ----------
def thread_task(name, first_resource, second_resource):
    
    log_event(name, "REQUEST", first_resource.name)
    
    acquired_first = first_resource.lock.acquire(timeout=2)
    if not acquired_first:
        log_event(name, "FAILED_FIRST", first_resource.name)
        return
    
    first_resource.owner = name
    log_event(name, "ACQUIRED", first_resource.name)
    
    # Simulate work
    time.sleep(random.uniform(0.5, 1.5))
    
    log_event(name, "REQUEST", second_resource.name)
    
    acquired_second = second_resource.lock.acquire(timeout=2)
    if not acquired_second:
        log_event(name, "WAITING", second_resource.name)
        
        # Simulated deadlock prevention (release first)
        first_resource.lock.release()
        first_resource.owner = None
        log_event(name, "RELEASED", first_resource.name)
        return
    
    second_resource.owner = name
    log_event(name, "ACQUIRED", second_resource.name)
    
    # Work with both resources
    time.sleep(random.uniform(0.5, 1.5))
    
    # Release resources
    second_resource.lock.release()
    first_resource.lock.release()
    
    log_event(name, "RELEASED", second_resource.name)
    log_event(name, "RELEASED", first_resource.name)

# ---------- SIMULATION ----------
def run_simulation():
    
    # Create resources
    R1 = Resource("R1")
    R2 = Resource("R2")
    
    # Create threads with conflicting order (deadlock scenario)
    t1 = threading.Thread(target=thread_task, args=("T1", R1, R2))
    t2 = threading.Thread(target=thread_task, args=("T2", R2, R1))
    
    t1.start()
    t2.start()
    
    t1.join()
    t2.join()
    
    print("\nSimulation Complete")
    
    # Save logs to file
    with open("thread_logs.csv", "w") as f:
        f.write("timestamp,thread,event,resource\n")
        for entry in event_log:
            f.write(f"{entry[0]},{entry[1]},{entry[2]},{entry[3]}\n")

# ---------- MAIN ----------
if __name__ == "__main__":
    run_simulation()
