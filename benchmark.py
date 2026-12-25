"""
Latency benchmark for your configured environments.

Starts the real server over stdio, the way an MCP client does, and times read-only tool calls
against your real accounts. Each tool gets one untimed warm-up call, then N timed calls; it
prints the median (p50) and 95th percentile (p95) round trip in milliseconds. Only tools your
configuration provides are timed. The BigQuery query reads Google's small public Shakespeare
sample table (about 6 MB), which is well inside BigQuery's free tier.

Usage:
    python3 benchmark.py           # 20 timed calls per tool
    python3 benchmark.py -n 50
"""
import argparse
import asyncio
import os
import statistics
import sys
import time
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

SERVER = Path(__file__).resolve().parent / "server.py"
SHAKESPEARE = ("SELECT corpus, SUM(word_count) AS words FROM `bigquery-public-data.samples.shakespeare` "
               "GROUP BY corpus ORDER BY words DESC")
CALLS = [
    ("list_environments", {}),
    ("aws_whoami", {}),
    ("s3_list_buckets", {}),
    ("lambda_list_functions", {}),
    ("ecs_list_clusters", {}),
    ("codebuild_list_projects", {}),
    ("athena_list_databases", {}),
    ("bq_list_datasets", {}),
    ("bq_query", {"sql": SHAKESPEARE, "max_results": 3}),
]


async def run(n: int) -> int:
    params = StdioServerParameters(command=sys.executable, args=[str(SERVER)], env=dict(os.environ))
    failed = 0
    async with stdio_client(params, errlog=open(os.devnull, "w")) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            available = {t.name for t in (await session.list_tools()).tools}
            print(f"{'tool':26} {'p50 ms':>8} {'p95 ms':>8}  errors")
            for tool, args in CALLS:
                if tool not in available:
                    continue
                await session.call_tool(tool, args)  # warm-up, not timed
                times, errors = [], 0
                for _ in range(n):
                    start = time.perf_counter()
                    result = await session.call_tool(tool, args)
                    times.append((time.perf_counter() - start) * 1000)
                    errors += bool(result.isError)
                p95 = statistics.quantiles(times, n=20)[18]
                print(f"{tool:26} {statistics.median(times):8.0f} {p95:8.0f}  {errors}/{n}")
                failed += errors
    return failed


def main():
    parser = argparse.ArgumentParser(description="Time read-only tool calls against your configured accounts.")
    parser.add_argument("-n", type=int, default=20, help="timed calls per tool (default 20)")
    args = parser.parse_args()
    if args.n < 2:
        parser.error("-n must be at least 2")
    sys.exit(1 if asyncio.run(run(args.n)) else 0)


if __name__ == "__main__":
    main()
