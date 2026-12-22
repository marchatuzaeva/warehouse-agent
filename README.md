# Warehouse Agent

A small language model (Llama 3.2, running locally) decides which warehouse robot takes which package.
I measured how good its decisions are, improved it step by step, and compared it with a simple rule.

**Main result:** on 30 levels that were never used for improving the AI, impossible decisions dropped by 77% (from 213 to 49). The simple rule is still faster.

## How it works

- The warehouse is a 10 x 10 grid with 5 robots, 20 packages and one charger.
- Moving costs battery. Some packages are urgent and count as late after 20 steps.
- For each decision, the AI gets the situation as text and picks one robot and one package.
- If the choice is impossible, for example because the battery is too low, the code blocks it. It counts as a mistake, and a simple rule makes that one choice instead.
- The comparison is a simple rule: oldest package first, nearest robot with enough battery.

## What I changed

| Version | Change |
|---|---|
| v1 | The AI only sees positions and battery numbers |
| v2 | Code calculates which robots have enough battery for each package |
| v3 | The AI is told to handle urgent packages first |
| v4 | Packages that no free robot can do right now are hidden |

## Results on the practice levels (1 to 30)

| | Simple rule | v1 | v2 | v3 | v4 |
|---|---|---|---|---|---|
| Impossible decisions (of 600) | 0 | 212 | 57 | 76 | 38 |
| Late urgent packages | 49 | 50 | 48 | 44 | 43 |
| Average delivery time (steps) | 19.3 | 22.0 | 21.4 | 22.0 | 21.9 |

In v3, mistakes went up. The likely reason: the AI picked urgent packages even when no free robot had enough battery for them. v4 fixed that, and mistakes were cut in half.

## Final test on new levels (101 to 130)

| | Simple rule | v1 | v4 |
|---|---|---|---|
| Impossible decisions (of 600) | 0 | 213 | 49 |
| Late urgent packages | 59 | 61 | 55 |
| Average delivery time (steps) | 20.1 | 22.2 | 23.1 |

## What I learned

Let the AI decide, but let normal code do the maths. The biggest improvement came from calculating the battery check in code instead of leaving it to the model.

## Limits

- The difference in late urgent packages is small and could be luck.
- v4 is slower than the simple rule and slower than v1 on the new levels.
- When the AI makes a mistake, the simple rule helps. So the late packages and delivery times are not the result of the AI alone.
- Only one small model was tested, and the warehouse is much simpler than a real one. For example, robots can't block each other.

## Run it

You need Python 3 and [Ollama](https://ollama.com). No other packages are needed.

```
ollama pull llama3.2
python main.py 7      # watch the simple rule play level 7
python ai.py 7        # the AI plays level 7
python ai.py test     # the AI plays levels 1 to 30
python final.py       # the final test
```

To test an older version, change `VERSION` at the top of `ai.py`.

## Use of AI

I built this project with Claude, which wrote most of the code. I ran the experiments and chose the improvements in v2 and v3.
