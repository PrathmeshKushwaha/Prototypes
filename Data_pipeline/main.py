import subprocess
import time
import signal
import sys

processes = []

def start_process(command):
    return subprocess.Popen(command)

def cleanup(signum=None, frame=None):
    print("Shutting down processes...")
    for p in processes:
        p.terminate()
    sys.exit(0)

signal.signal(signal.SIGINT, cleanup)
signal.signal(signal.SIGTERM, cleanup)

# start ingestion
processes.append(start_process(["python", "ingestion.py"]))

# start transform loop
processes.append(start_process([
    "python",
    "-c",
    "import time,os; "
    "print('Transform scheduler running'); "
    "while True: os.system('python transform.py'); time.sleep(300)"
]))

# start dashboard
processes.append(start_process(["python", "dashboard.py"]))

# keep running
while True:
    time.sleep(1)
