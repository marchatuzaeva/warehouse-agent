"""The AI boss: a language model decides which robot takes which package.

Play one level:       python ai.py 7
Play levels 1 to 30:  python ai.py test
"""
import json
import sys
import urllib.error
import urllib.request

from warehouse import Warehouse, distance

# v1: the AI only sees positions and battery numbers.
# v2: we also calculate which robots have enough battery for each package.
# v3: like v2, and we tell the AI to handle urgent packages first.
# v4: like v3, but packages that no free robot can do right now are hidden.
VERSION = "v4"
MODEL = "llama3.2"
MAX_STEPS = 500

# ---- What we tell the AI. This is the part to improve. ----

BASIC = """You are the boss of 5 warehouse robots.
Send the nearest free robot to each package."""

URGENT = """
Always choose a package with "urgent: yes" first.
Only choose a package with "urgent: no" if no urgent package is waiting."""


def instructions():
    return BASIC + URGENT if VERSION in ("v3", "v4") else BASIC


def describe(robots, packages, warehouse):
    """Turn the warehouse into text, because the AI can't see the map."""
    lines = ["Free robots:"]
    for r in robots:
        lines.append(f"- Robot {r.name}: position {r.position}, battery {r.battery}")
    lines.append("Waiting packages:")
    for p in packages:
        urgent = "yes" if p.urgent else "no"
        lines.append(f"- {p.name}: pickup {p.pickup}, dropoff {p.dropoff}, urgent: {urgent}")
        if VERSION in ("v2", "v3", "v4"):
            able = [r.name for r in robots if warehouse.can_do(r, p)]
            lines.append(f"  Robots with enough battery for {p.name}: "
                         f"{', '.join(able) or 'none'}")
    lines.append("Choose one robot and one package.")
    return "\n".join(lines)


# ---- Talking to the AI ----

def ask_ai(robots, packages, warehouse):
    """Send the situation to Ollama. Returns a robot name and a package name."""
    question = {
        "model": MODEL,
        "stream": False,
        "options": {"temperature": 0, "seed": 1},
        "messages": [
            {"role": "system", "content": instructions()},
            {"role": "user", "content": describe(robots, packages, warehouse)},
        ],
        # The answer must have exactly this form.
        "format": {
            "type": "object",
            "properties": {
                "robot": {"type": "string", "enum": [r.name for r in robots]},
                "package": {"type": "string", "enum": [p.name for p in packages]},
            },
            "required": ["robot", "package"],
        },
    }
    request = urllib.request.Request(
        "http://127.0.0.1:11434/api/chat",
        data=json.dumps(question).encode(),
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(request, timeout=300) as reply:
        text = json.load(reply)["message"]["content"]
    try:
        answer = json.loads(text)
        return answer["robot"], answer["package"]
    except (ValueError, KeyError, TypeError):
        return None, None


def simple_choice(robots, packages, warehouse):
    """The simple rule for one choice: oldest possible package, nearest robot."""
    for package in packages:
        able = [r for r in robots if warehouse.can_do(r, package)]
        if able:
            return min(able, key=lambda r: distance(r.position, package.pickup)), package


def ai_boss(warehouse, show=False):
    """Ask the AI for one choice at a time until nothing more can be done."""
    robots = warehouse.free_robots()
    packages = warehouse.waiting_packages()
    choices = []
    while any(warehouse.can_do(r, p) for r in robots for p in packages):
        shown = packages
        if VERSION == "v4":
            shown = [p for p in packages
                     if any(warehouse.can_do(r, p) for r in robots)]
        robot_name, package_name = ask_ai(robots, shown, warehouse)
        robot = next((r for r in robots if r.name == robot_name), None)
        package = next((p for p in packages if p.name == package_name), None)
        note = ""
        if not robot or not package or not warehouse.can_do(robot, package):
            # Safety net: block the impossible choice, use the simple rule once.
            warehouse.rejected += 1
            note = "   (AI choice was impossible, simple rule helped)"
            robot, package = simple_choice(robots, packages, warehouse)
        if show:
            print(f"Time {warehouse.time:3}: robot {robot.name} -> {package.name}{note}",
                  flush=True)
        choices.append((robot, package))
        robots.remove(robot)
        packages.remove(package)
    return choices


# ---- Playing ----

def play(level, show=False):
    warehouse = Warehouse(level)
    while not warehouse.finished() and warehouse.time < MAX_STEPS:
        warehouse.step(lambda w: ai_boss(w, show))
    return warehouse.results()


def test():
    late = mistakes = 0
    time = 0
    levels = range(1, 31)
    with open(f"results_{VERSION}.csv", "w") as file:
        file.write("level,late_urgent,average_time,ai_mistakes\n")
        for level in levels:
            r = play(level)
            late += r["late_urgent"]
            mistakes += r["rejected"]
            time += r["average_time"]
            file.write(f"{level},{r['late_urgent']},{r['average_time']:.2f},{r['rejected']}\n")
            print(f"Level {level:2}: late urgent = {r['late_urgent']}, "
                  f"AI mistakes = {r['rejected']}", flush=True)
    print(f"\nAI version: {VERSION}")
    print(f"TOTAL late urgent packages: {late}")
    print(f"TOTAL AI mistakes:          {mistakes}")
    print(f"Average delivery time:      {time / len(levels):.1f} steps")


if __name__ == "__main__":
    choice = sys.argv[1] if len(sys.argv) > 1 else "7"
    try:
        if choice == "test":
            test()
        else:
            print(f"AI {VERSION} plays level {choice}. This can take a few minutes.\n")
            r = play(int(choice), show=True)
            print(f"\nDelivered:            {r['delivered']} of 20")
            print(f"Average time:         {r['average_time']:.1f} steps")
            print(f"Late urgent packages: {r['late_urgent']}")
            print(f"AI mistakes:          {r['rejected']}")
    except urllib.error.HTTPError as error:
        print("Ollama answered with an error:", error.read().decode())
    except urllib.error.URLError:
        print("Can't reach Ollama. Start the Ollama app and try again.")
