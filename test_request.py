import time
from urllib.error import HTTPError
from urllib.request import urlopen

url = "http://127.0.0.1:8080/"

start = time.perf_counter()

try:
    response = urlopen(url, timeout=5)
    response.read()
    status = response.status
    response.close()
except HTTPError as error:
    status = error.code
    error.read()
    error.close()

end = time.perf_counter()
seconds = end - start

print("HTTP status:", status)
print("Time in seconds:", seconds)

with open("results.csv", "a") as file:
    file.write(f"{status},{seconds:.6f}\n")
