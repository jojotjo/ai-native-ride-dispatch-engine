import asyncio

async def fetch_live_eta(rider_name):
    print(f"[AsyncIO] Fetching live GPS ETA for {rider_name}...")
    await asyncio.sleep(1.5)
    return f"[AsyncIO] {rider_name}'s cab is 2 mins away!"


async def broadcast_live_etas(rides):
        tasks = []

        for ride in rides:
            task = asyncio.create_task(fetch_live_eta(ride.rider_name))
            tasks.append(task)

        results = await asyncio.gather(*tasks)

        for result in results:
            print(f"- {result}")