import time
import hashlib
import math
import re

# ++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++
# HyperLogLog implementation
# ++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++


class HyperLogLog:
    def __init__(self, b=10):
        """ "
        b - number of bits
        m - 2^b registers
        """
        self.b = b
        self.m = 1 << b
        self.registers = [0] * self.m

    def _hash(self, value: str) -> int:
        return int(hashlib.md5(value.encode()).hexdigest(), 16)

    def add(self, value: str):
        x = self._hash(value)
        idx = x >> (128 - self.b)
        w = x & ((1 << (128 - self.b)) - 1)
        self.registers[idx] = max(self.registers[idx], self._rho(w, 128 - self.b))

    @staticmethod
    def _rho(w: int, max_bits: int) -> int:
        if w == 0:
            return max_bits + 1
        return max_bits - w.bit_length() + 1

    def count(self) -> float:
        alpha = 0.7213 / (1 + 1.079 / self.m)
        z = sum(2.0**-r for r in self.registers)
        estimate = alpha * self.m * self.m / z

        # ---- Small range correction (Linear Counting) ----
        zeros = self.registers.count(0)
        if estimate <= 2.5 * self.m and zeros > 0:
            estimate = self.m * math.log(self.m / zeros)

        return estimate


# ++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++
# Load IP address from lod file
# ++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++
ip_pattern = re.compile(r"\b\d{1,3}(?:\.\d{1,3}){3}\b")


def load_ips(file_path: str):
    ips = []
    with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
        for line in f:
            match = ip_pattern.search(line)
            if match:
                ips.append(match.group())
    return ips


# ++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++
# Exact unique count
# ++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++
def exact_unique_count(ips):
    start = time.time()
    result = len(set(ips))
    duration = time.time() - start
    return result, duration


# ++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++
# HyperLogLog unique count
# ++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++
def hll_unique_count(ips):
    hll = HyperLogLog(b=10)

    start = time.time()
    for ip in ips:
        hll.add(ip)
    result = hll.count()
    duration = time.time() - start
    return result, duration


# ++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++
# Main
# ++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++
if __name__ == "__main__":
    file_path = "lms-stage-access.log"

    ips = load_ips(file_path)

    exact_count, exact_time = exact_unique_count(ips)
    hll_count, hll_time = hll_unique_count(ips)

    print("\nResults of comparison:\n")
    print(f"{'':25} Exact count: HyperLogLog:")
    print(f"Unique elements: {exact_count:15.2f}{hll_count:14.2f}")
    print(f"Execution time (sec):{exact_time:14.8f}{hll_time:14.8f}")
