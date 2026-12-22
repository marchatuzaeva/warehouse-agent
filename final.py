"""The final test: 30 new levels that were never used for improving the AI.

Run it with:  python final.py
"""
import urllib.error

import ai
from rules import nearest_robot
from warehouse import Warehouse

LEVELS = range(101, 131)


def play_rule(level):
    warehouse = Warehouse(level)
    while not warehouse.finished() and warehouse.time < ai.MAX_STEPS:
        warehouse.step(nearest_robot)
    return warehouse.results()


def run(name, play):
    late = mistakes = time = 0
    with open(f"final_{name}.csv", "w") as file:
        file.write("level,late_urgent,average_time,ai_mistakes\n")
        for level in LEVELS:
            r = play(level)
            late += r["late_urgent"]
            mistakes += r["rejected"]
            time += r["average_time"]
            file.write(f"{level},{r['late_urgent']},{r['average_time']:.2f},{r['rejected']}\n")
            print(f"{name}: level {level} done", flush=True)
    return f"{name:6} late urgent: {late:3}   mistakes: {mistakes:3}   average time: {time / len(LEVELS):.1f}"


if __name__ == "__main__":
    try:
        lines = [run("rule", play_rule)]
        for version in ("v1", "v4"):
            ai.VERSION = version
            lines.append(run(version, ai.play))
        print("\nFINAL RESULT")
        print("\n".join(lines))
    except urllib.error.URLError:
        print("Can't reach Ollama. Start the Ollama app and try again.")
