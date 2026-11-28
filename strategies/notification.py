# ------------------------------------------------------------------------------
# NOTIFICATION LAYER (SOLID: Dependency Inversion Principle)
# ------------------------------------------------------------------------------

from abc import ABC, abstractmethod
import time

class Notifier(ABC):
    @abstractmethod
    def send(self, message):
        pass
    
class SMSNotifier(Notifier):  
    def send(self, message):
        print(f"[SMS] {message}...")
        time.sleep(2)
        print(f"[SMS] Delivered: {message}")

class EmailNotifier(Notifier):
    def send(self, message):
        print(f"EMAIL {message}")