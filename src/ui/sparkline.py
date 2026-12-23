"""Small, independently scaled monthly trend lines for the overview."""
from html import escape
import pandas as pd


def monthly_sparkline(monthly, field, color):
    if len(monthly) < 2:
        return ""
    dates = pd.PeriodIndex(monthly["Month"], freq="M").asi8
    values = monthly[field].astype(float)
    low, high = values.min(), values.max()
    path = []
    dots = []
    last = None
    for date, value in zip(dates, values):
        if pd.isna(value):
            continue
        x = 2 + 196*(date-dates[0])/max(1, dates[-1]-dates[0])
        y = 16 if high == low else 29 - 26*(value-low)/(high-low)
        cmd = "L" if last == date-1 else "M"
        path.append(f"{cmd}{x:.2f},{y:.2f}")
        dots.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="1.25"/>')
        last = date
    if len(dots) < 2:
        return ""
    desc = escape(f"Monthly {field.replace('_', ' ')} from {monthly['Month'].iloc[0]} "
                  f"to {monthly['Month'].iloc[-1]}. Range {low:,.2f} to {high:,.2f}.")
    return (f'<svg class="ni-spark" role="img" aria-label="{desc}" viewBox="0 0 200 32" '
            f'preserveAspectRatio="none" fill="{escape(color)}"><title>{desc}</title>'
            f'<path d="{" ".join(path)}" fill="none" pathLength="1" '
            f'stroke="{escape(color)}" stroke-width="1.8" '
            f'stroke-linejoin="round"/>{"".join(dots)}</svg>')
