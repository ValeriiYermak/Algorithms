import hashlib


class BloomFilter:
    def __init__(self, size: int, num_hashes: int):
        if size <= 0 or num_hashes <= 0:
            raise ValueError("Size and num_hashes must be positive")
        self.size = size
        self.num_hashes = num_hashes
        self.bit_array = [0] * size

    def _hashes(self, item: str):
        """Generate multiple hash values for the item"""
        item_bytes = item.encode("utf-8")
        for i in range(self.num_hashes):
            hash_digest = hashlib.md5(item_bytes + i.to_bytes(1, "little")).hexdigest()
            yield int(hash_digest, 16) % self.size

    def add(self, item: str):
        if not isinstance(item, str):
            return
        for index in self._hashes(item):
            self.bit_array[index] = 1

    def contains(self, item: str) -> bool:
        if not isinstance(item, str):
            return False
        return all(self.bit_array[index] for index in self._hashes(item))


def check_password_uniqueness(bloom_filter: BloomFilter, passwords: list) -> dict:
    results = {}

    for password in passwords:
        # Handling invalid or empty values
        if not isinstance(password, str) or password == "":
            results[password] = "Invalid password"
            continue
        if bloom_filter.contains(password):
            results[password] = "Already exists"
        else:
            results[password] = "Unique"
            bloom_filter.add(password)
    return results


if __name__ == "__main__":
    bloom = BloomFilter(size=1000, num_hashes=3)

    existing_passwords = ["password123", "admin", "qwerty123"]
    for pwd in existing_passwords:
        bloom.add(pwd)

    new_passwords_to_check = ["password123", "newpassword", "admin123", "guest"]
    results = check_password_uniqueness(bloom, new_passwords_to_check)

    for password, status in results.items():
        print(f"Password '{password}'- {status}.")
