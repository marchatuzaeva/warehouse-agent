"""Watch one warehouse day:      python main.py
Choose another situation:     python main.py 7
"""
import sys
import time

from rules import nearest_robot
from warehouse import Warehouse

MAX_STEPS = 500

seed = int(sys.argv[1]) if len(sys.argv) > 1 else 1
warehouse = Warehouse(seed)

while not warehouse.finished() and warehouse.time < MAX_STEPS:
    warehouse.step(nearest_robot)
    print("\033[H\033[J" + warehouse.draw())   # clear the screen, then draw
    time.sleep(0.2)

result = warehouse.results()
print(f"\nDelivered:            {result['delivered']} of {len(warehouse.packages)}")
print(f"Average time:         {result['average_time']:.1f} steps")
print(f"Late urgent packages: {result['late_urgent']}")
print(f"Blocked choices:      {result['rejected']}")
