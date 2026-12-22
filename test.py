"""The scoreboard: plays levels 1 to 30 and shows the score.

Run it with:  python test.py
"""
from rules import nearest_robot
from warehouse import Warehouse

BOSS = nearest_robot      # who decides? later we put your AI here
LEVELS = range(1, 31)     # levels 1 to 30
MAX_STEPS = 500

total_late = 0
total_time = 0

for level in LEVELS:
    warehouse = Warehouse(level)
    while not warehouse.finished() and warehouse.time < MAX_STEPS:
        warehouse.step(BOSS)
    result = warehouse.results()
    total_late += result["late_urgent"]
    total_time += result["average_time"]
    print(f"Level {level:2}: late urgent packages = {result['late_urgent']}")

print()
print(f"TOTAL late urgent packages: {total_late}")
print(f"Average delivery time:      {total_time / len(LEVELS):.1f} steps")
