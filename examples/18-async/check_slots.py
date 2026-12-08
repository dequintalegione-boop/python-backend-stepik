import asyncio


async def get_slot(code, delay):
    await asyncio.sleep(delay)
    return code


async def main():
    async with asyncio.TaskGroup() as group:
        yoga = group.create_task(get_slot("Y01", 0.02))
        swim = group.create_task(get_slot("S01", 0.01))
    print(yoga.result(), swim.result())


if __name__ == "__main__":
    asyncio.run(main())
