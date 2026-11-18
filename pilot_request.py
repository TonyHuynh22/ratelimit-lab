import sys
import time
from urllib.error import HTTPError
from urllib.request import urlopen

trial = sys.argv[1]
client = sys.argv[2]
setup = sys.argv[3]

url = "http://web/"
if setup == "shared":
    url = "http://gateway/"

start = time.perf_counter()

try:
    with urlopen(url, timeout=5) as response:
        response.read()
        status = response.status
except HTTPError as error:
    with error:
        error.read()
        status = error.code

seconds = time.perf_counter() - start
print(f"{trial},{client},{setup},{status},{seconds:.6f}")
