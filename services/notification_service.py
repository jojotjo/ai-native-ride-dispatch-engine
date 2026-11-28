from concurrent.futures import ThreadPoolExecutor
from strategies.notification import Notifier


class NotificationService:
    """Responsible solely for dispatching ride notifications concurrently."""

    def __init__(self, notifier: Notifier, max_workers: int = 5):
        self.notifier = notifier
        self.max_workers = max_workers

    def notify_riders(self, rides: list) -> None:
        messages = [f"Receipt for {ride}" for ride in rides]
        with ThreadPoolExecutor(max_workers=self.max_workers) as executor:
            list(executor.map(self.notifier.send, messages))
