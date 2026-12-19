"""Fit a regularized linear trend to each user's completed seven-day periods."""
from datetime import timedelta
from decimal import Decimal

from django.db.models import Sum


def forecast(expenses, today):
    start = today - timedelta(days=56)
    days = (expenses.filter(date__gte=start, date__lt=today)
            .values('date').annotate(total=Sum('amount')).order_by('date'))
    weeks = [Decimal(0)] * 8
    for row in days:
        weeks[(row['date'] - start).days // 7] += row['total']
    while weeks and not weeks[0]:
        weeks.pop(0)
    n = len(weeks)
    result = {'count': n, 'start': today, 'end': today + timedelta(days=6)}
    if sum(value > 0 for value in weeks) < 3:
        return result

    # Ridge regression with a free intercept and a fixed slope penalty.
    mean = sum(weeks) / n
    center = Decimal(n - 1) / 2
    x = [i - center for i in range(n)]
    slope = sum(t * y for t, y in zip(x, weeks)) / (sum(t*t for t in x) + 4)
    estimate = max(Decimal(0), mean + slope * (n - center))
    peak = max(*weeks, estimate)
    bars = [{'date': today - timedelta(days=7*(n-i)), 'amount': value,
             'height': round(value * 100 / peak)}
            for i, value in enumerate(weeks + [estimate])]
    result.update(estimate=estimate, average=mean, bars=bars)
    return result
