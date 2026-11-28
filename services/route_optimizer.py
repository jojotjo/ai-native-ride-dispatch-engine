import multiprocessing


def calculate_route_complexity(rider_name, distance_km, result_queue):
    """Multiprocessing Worker: Simulates a CPU-bound math workload.

    Must be a top-level function on Windows so multiprocessing can pickle/serialize it.
    Bypasses Python's Global Interpreter Lock (GIL) by running on a separate CPU core.
    """
    score = sum((i % 7) * distance_km for i in range(5_000_000))
    result_queue.put((rider_name, score))


def run_route_optimization(rides):
    result_queue = multiprocessing.Queue()
    processes = []

    for ride in rides:
        p = multiprocessing.Process(
            target=calculate_route_complexity,
            args=(ride.rider_name, ride.distance_km, result_queue),
        )
        p.start()
        processes.append(p)

    for p in processes:
        p.join()

    while not result_queue.empty():
        rider, score = result_queue.get()
        print(f"[CPU Process] Route Score for {rider}: {score}")
