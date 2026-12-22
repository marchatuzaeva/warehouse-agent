"""Ways to decide which robot takes which package.

Each one gets the warehouse and returns a list of (robot, package) pairs.
Later, your AI will be another function like this one.
"""
from warehouse import distance


def nearest_robot(warehouse):
    """Oldest package first; the nearest robot with enough battery takes it."""
    free = warehouse.free_robots()
    choices = []
    for package in warehouse.waiting_packages():
        able = [r for r in free if warehouse.can_do(r, package)]
        if able:
            best = min(able, key=lambda r: distance(r.position, package.pickup))
            choices.append((best, package))
            free.remove(best)
    return choices
