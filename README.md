# AI-Native Ride-Dispatch & Fleet Orchestration Engine

A modular, thread-safe ride-dispatch, dynamic pricing, and payment settlement engine built in Python. Designed around Low-Level Design (LLD) principles, hybrid concurrency/parallelism, and isolated unit testing, serving as the deterministic core for an upcoming Agentic AI & Model Context Protocol (MCP) orchestration layer.

## Key Engineering Highlights

* **Layered & Ports-and-Adapters Architecture:** Strictly separates domain models, swappable business strategies, concurrency services, and reporting so dependencies flow downward without circular imports.
* **Composition Over Inheritance (Strategy + Decorator Patterns):** Eliminates ride subclass explosion by injecting `FareStrategy` (`StandardFare`, `LuxuryFare`, `SurgeDecorator`) and `PaymentStrategy` (`UPIPayment`, `CardPayment`) into a single `Ride` entity at runtime.
* **Single Responsibility Principle (SRP):** Isolates fleet state management (`FleetManager`) from thread-pooled notifications (`NotificationService`), payment settlement (`PaymentProcessor`), CPU route optimization (`route_optimizer`), and async GPS tracking (`gps_tracker`).
* **Hybrid Concurrency & Parallelism:**
  * **I/O-Bound Concurrency (`ThreadPoolExecutor` + `threading.Lock`):** Dispatches SMS/Email alerts concurrently and settles fares into `FleetWallet` with mutex locking and payment idempotency guards to prevent race conditions and double-charging.
  * **CPU-Bound Parallelism (`Multiprocessing`):** Offloads heavy route complexity calculations to separate CPU cores to bypass Python's Global Interpreter Lock (GIL).
  * **Non-Blocking Event Loop (`AsyncIO`):** Broadcasts live GPS ETA updates concurrently via async coroutines.
* **Production Unit Testing (`Pytest` & `unittest`):** 22 automated tests utilizing `@pytest.fixture`, `@pytest.mark.parametrize`, custom domain exception assertions (`pytest.raises`), and `unittest.mock` (`Mock`, `patch`) for fast, I/O-isolated verification.

## System Architecture

<!-- <img width="5068" height="8192" alt="Ride Payment Strategy Architecture" src="https://github.com/user-attachments/assets/637583d4-948d-44e9-8ed0-e331f2c9b722" /> -->

```mermaid
classDiagram
    direction TB

    namespace Entry_and_Reporting_Layer {
        class MainAndReporting {
            <<main.py / reporting>>
            +Wires Dependency Injection
            +Formats Fleet Summaries
        }
    }

    namespace Service_and_Domain_Layer {
        class FleetManager {
            +add_ride(ride)
            +total_earnings()
            +average_rating()
        }

        class NotificationService {
            +notify_riders() ThreadPoolExecutor
        }

        class PaymentProcessor {
            +process_rides() ThreadPool + Lock
        }

        class Ride {
            -ride_id: str
            -_distance_km: float
            -fare_strategy: FareStrategy
            -payment_strategy: PaymentStrategy
            -is_paid: bool
            +calculate_fare()
            +execute_payment()
        }

        class Notifier {
            <<ABC>>
        }
        class SMSNotifier
        class EmailNotifier

        class FleetWallet {
            -_balance: float
            -_lock: Lock
        }
    }

    namespace Strategy_Layer {
        class FareStrategy {
            <<ABC>>
        }
        class StandardFare
        class LuxuryFare
        class SurgeDecorator

        class PaymentStrategy {
            <<ABC>>
        }
        class UPIPayment
        class CardPayment
    }

    MainAndReporting --> FleetManager : orchestrates
    MainAndReporting --> NotificationService : orchestrates
    MainAndReporting --> PaymentProcessor : orchestrates

    FleetManager --> Ride : manages
    NotificationService --> Notifier : depends on
    Notifier <|-- SMSNotifier
    Notifier <|-- EmailNotifier

    PaymentProcessor --> FleetWallet : settles
    PaymentProcessor --> Ride : calls

    Ride o-- FareStrategy : delegates
    Ride o-- PaymentStrategy : delegates

    FareStrategy <|-- StandardFare
    FareStrategy <|-- LuxuryFare
    FareStrategy <|-- SurgeDecorator
    SurgeDecorator o-- FareStrategy : wraps

    PaymentStrategy <|-- UPIPayment
    PaymentStrategy <|-- CardPayment
```

## Project Structure

```text
ai-native-ride-dispatch-engine/
├── main.py                         # Application entry point & dependency wiring
├── exceptions.py                   # Custom domain exceptions (FleetError hierarchy)
├── .gitignore
├── models/
│   ├── __init__.py
│   ├── ride.py                     # Core Ride entity with encapsulation & idempotent payments
│   └── wallet.py                   # Thread-safe FleetWallet ledger
├── strategies/
│   ├── __init__.py
│   ├── fare.py                     # FareStrategy ABC, StandardFare, LuxuryFare, SurgeDecorator
│   ├── payment.py                  # PaymentStrategy ABC, UPIPayment, CardPayment
│   └── notification.py             # Notifier ABC, SMSNotifier, EmailNotifier
├── services/
│   ├── __init__.py
│   ├── fleet_manager.py            # Active ride registry & fleet analytics
│   ├── notification_service.py     # Thread-pooled notification dispatcher
│   ├── payment_processor.py        # Concurrent payment settlement worker
│   ├── gps_tracker.py              # AsyncIO live GPS ETA broadcaster
│   └── route_optimizer.py          # Multiprocessing CPU-bound route scorer
├── reporting/
│   ├── __init__.py
│   └── fleet_reporter.py           # Console fleet summary formatter
└── tests/
    ├── __init__.py
    ├── conftest.py                 # Shared Pytest fixtures & mock interfaces
    ├── test_fare.py                # Parameterized pricing & surge boundary tests
    ├── test_ride.py                # Domain validation, exception & idempotency tests
    ├── test_services.py            # Service concurrency & mock/patch isolation tests
    └── test_unittest_wallet.py     # Standard unittest.TestCase comparison suite
```

## Getting Started

### Prerequisites

* Python 3.11+
* `pytest` (for running the test suite)

### Installation & Running the Simulation

```bash
git clone https://github.com/<your-username>/ai-native-ride-dispatch-engine.git
cd ai-native-ride-dispatch-engine

# Install pytest
pip install pytest

# Run the fleet dispatch simulation
python main.py
```

### Running the Test Suite

```bash
# Run all 22 unit tests with verbose output
pytest -v
```

## Upcoming AI-Native Roadmap

Built atop this deterministic LLD core, the next phases integrate an AI-Native orchestration layer:

1. **Structured Natural-Language Booking (`ai/prompts.py`):** Few-shot & Chain-of-Thought prompting with Pydantic schemas to parse unstructured rider requests into validated `Ride` bookings and step-by-step fare explanations.
2. **Policy-Grounded RAG (`ai/policy_rag.py`):** Retrieval-Augmented Generation over cancellation, surge, and refund policies with LangSmith tracing and evaluation.
3. **Model Context Protocol (`mcp_server/server.py`):** Exposing `FleetManager` and `PaymentProcessor` capabilities as stateless MCP tools.
4. **Autonomous Ride Concierge (`ai/concierge_agent.py`):** Multi-tool agentic workflow handling ride modifications, policy checks, and human-in-the-loop refund approvals.
