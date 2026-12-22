"""The warehouse: robots, packages and the rules of the world."""
import random
from dataclasses import dataclass

SIZE = 10            # the map is 10 x 10 squares
CHARGER = (0, 0)     # where robots charge
FULL_BATTERY = 60    # one move costs 1 battery
URGENT_LIMIT = 20    # an urgent package is late after this many steps


@dataclass
class Package:
    name: str
    pickup: tuple
    dropoff: tuple
    urgent: bool
    appears_at: int
    taken: bool = False
    delivered_at: int = None


@dataclass
class Robot:
    name: str
    position: tuple
    battery: int
    job: Package = None
    carrying: bool = False
    charging: bool = False


def distance(a, b):
    """Number of moves between two squares (no diagonal moves)."""
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


class Warehouse:
    def __init__(self, seed, robots=5, packages=20):
        # The same seed always creates the same situation, so tests are fair.
        rng = random.Random(seed)

        def square():
            return (rng.randrange(SIZE), rng.randrange(SIZE))

        self.time = 0
        self.rejected = 0    # impossible choices that were blocked
        self.robots = [Robot(str(i + 1), square(), rng.randint(30, FULL_BATTERY))
                       for i in range(robots)]
        self.packages = [Package(f"P{i + 1}", square(), square(),
                                 rng.random() < 0.3, rng.randrange(40))
                         for i in range(packages)]
        self.packages.sort(key=lambda p: p.appears_at)

    def waiting_packages(self):
        return [p for p in self.packages
                if p.appears_at <= self.time and not p.taken]

    def free_robots(self):
        return [r for r in self.robots if r.job is None]

    def can_do(self, robot, package):
        """Enough battery to fetch, deliver and still reach the charger?"""
        needed = (distance(robot.position, package.pickup)
                  + distance(package.pickup, package.dropoff)
                  + distance(package.dropoff, CHARGER))
        return robot.battery >= needed

    def assign(self, robot, package):
        """Give a job to a robot. Impossible choices are blocked."""
        if (robot not in self.free_robots()
                or package not in self.waiting_packages()
                or not self.can_do(robot, package)):
            self.rejected += 1
            return
        robot.job = package
        robot.charging = False
        package.taken = True

    def step(self, decide):
        """One moment in time: decide who does what, then everyone moves."""
        for robot, package in decide(self):
            self.assign(robot, package)
        self.time += 1
        for robot in self.robots:
            self.move(robot)

    def move(self, robot):
        if robot.job:
            target = robot.job.dropoff if robot.carrying else robot.job.pickup
            self.move_towards(robot, target)
            if robot.position == target:
                if robot.carrying:
                    robot.job.delivered_at = self.time
                    robot.job = None
                    robot.carrying = False
                else:
                    robot.carrying = True
            return

        # No job: charge if the battery is low or too weak for waiting work.
        waiting = self.waiting_packages()
        too_weak = waiting and not any(self.can_do(robot, p) for p in waiting)
        if robot.battery < 25 or too_weak:
            robot.charging = True
        if robot.charging:
            if robot.position == CHARGER:
                robot.battery = min(FULL_BATTERY, robot.battery + 10)
                if robot.battery == FULL_BATTERY:
                    robot.charging = False
            else:
                self.move_towards(robot, CHARGER)

    def move_towards(self, robot, target):
        x, y = robot.position
        if x != target[0]:
            x += 1 if target[0] > x else -1
        elif y != target[1]:
            y += 1 if target[1] > y else -1
        else:
            return
        robot.position = (x, y)
        robot.battery -= 1

    def finished(self):
        return all(p.delivered_at is not None for p in self.packages)

    def results(self):
        done = [p for p in self.packages if p.delivered_at is not None]
        times = [p.delivered_at - p.appears_at for p in done]
        late = [p for p in self.packages if p.urgent and
                (p.delivered_at is None
                 or p.delivered_at - p.appears_at > URGENT_LIMIT)]
        return {"delivered": len(done),
                "average_time": sum(times) / len(times) if times else 0,
                "late_urgent": len(late),
                "rejected": self.rejected}

    def draw(self):
        grid = [["." for _ in range(SIZE)] for _ in range(SIZE)]
        grid[CHARGER[1]][CHARGER[0]] = "C"
        for p in self.waiting_packages():
            grid[p.pickup[1]][p.pickup[0]] = "!" if p.urgent else "p"
        for r in self.robots:
            grid[r.position[1]][r.position[0]] = r.name
        lines = [" ".join(row) for row in grid]
        lines.append(f"\nTime {self.time}   Waiting {len(self.waiting_packages())}")
        for r in self.robots:
            if r.job:
                doing = ("delivering " if r.carrying else "fetching ") + r.job.name
            else:
                doing = "charging" if r.charging else "free"
            lines.append(f"Robot {r.name}: battery {r.battery:2}  {doing}")
        return "\n".join(lines)
