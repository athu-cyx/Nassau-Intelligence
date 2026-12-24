"""One product decision policy for executive, detail and evidence views."""
TOLERANCE_PP = 0.25
ORDER = {"Critical": 0, "High": 1, "Medium": 2, "Monitor": 3}


def decision(sales, profit, lines, target):
    delta = target - profit * 100 / sales
    gap = max(0., target * sales / 100 - profit)
    if profit >= 0 and delta <= TOLERANCE_PP + 1e-8:
        return "Monitor", 0.
    score = (75 * gap / (gap + 250) + 15 * min(max(delta, 0) / 20, 1)
             + 10 * min(lines / 50, 1))
    score = round(score, 2)
    return ("Critical" if profit < 0 else "High" if score >= 60 else "Medium"), score
