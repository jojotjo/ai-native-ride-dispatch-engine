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

    %% Layer & Service Flows
    MainAndReporting --> FleetManager : orchestrates
    MainAndReporting --> NotificationService : orchestrates
    MainAndReporting --> PaymentProcessor : orchestrates

    FleetManager --> Ride : manages
    NotificationService --> Notifier : depends on
    Notifier <|-- SMSNotifier
    Notifier <|-- EmailNotifier

    PaymentProcessor --> FleetWallet : settles
    PaymentProcessor --> Ride : calls

    %% Strategy Composition & Inheritance
    Ride o-- FareStrategy : delegates
    Ride o-- PaymentStrategy : delegates

    FareStrategy /ai-native-ride-dispatch-engine.git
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
