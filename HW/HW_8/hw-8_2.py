import random
import time
from typing import Dict
from collections import deque


class SlidingWindowRateLimiter:
    def __init__(self, window_size: int = 10, max_requests: int = 1):
        self.window_size = window_size
        self.max_requests = max_requests
        # історія повідомлень: user_id -> deque[timestamps]
        self.history: Dict[str, deque] = {}

    def _cleanup_window(self, user_id: str, current_time: float) -> None:
        """
        Видаляє застарілі timestamps, які вийшли за межі sliding window
        """
        if user_id not in self.history:
            return

        window = self.history[user_id]
        while window and current_time - window[0] >= self.window_size:
            window.popleft()

    def can_send_message(self, user_id: str) -> bool:
        current_time = time.time()

        if user_id not in self.history:
            return True

        self._cleanup_window(user_id, current_time)
        return len(self.history[user_id]) < self.max_requests

    def record_message(self, user_id: str) -> bool:
        current_time = time.time()

        if user_id not in self.history:
            self.history[user_id] = deque()

        self._cleanup_window(user_id, current_time)

        if len(self.history[user_id]) < self.max_requests:
            self.history[user_id].append(current_time)
            return True

        return False

    def time_until_next_allowed(self, user_id: str) -> float:
        current_time = time.time()

        if user_id not in self.history or not self.history[user_id]:
            return 0.0

        self._cleanup_window(user_id, current_time)

        if len(self.history[user_id]) < self.max_requests:
            return 0.0

        oldest = self.history[user_id][0]
        wait_time = self.window_size - (current_time - oldest)
        return max(0.0, wait_time)

def test_rate_limiter():
    limiter = SlidingWindowRateLimiter(window_size=10, max_requests=1)

    print("\n=== Симуляція потоку повідомлень ===")
    for message_id in range(1, 11):
        user_id = message_id % 5 + 1

        result = limiter.record_message(str(user_id))
        wait_time = limiter.time_until_next_allowed(str(user_id))

        print(f"Повідомлення {message_id:2d} | Користувач {user_id} | "
              f"{'✓' if result else f'× (очікування {wait_time:.1f}с)'}")

        time.sleep(random.uniform(0.1, 1.0))

    print("\nОчікуємо 4 секунди...")
    time.sleep(4)

    print("\n=== Нова серія повідомлень після очікування ===")
    for message_id in range(11, 21):
        user_id = message_id % 5 + 1

        result = limiter.record_message(str(user_id))
        wait_time = limiter.time_until_next_allowed(str(user_id))

        print(f"Повідомлення {message_id:2d} | Користувач {user_id} | "
              f"{'✓' if result else f'× (очікування {wait_time:.1f}с)'}")

        time.sleep(random.uniform(0.1, 1.0))


if __name__ == "__main__":
    test_rate_limiter()
