"""Примерен отчет за демото на AI Координатор.

Отпечатва Markdown таблица. Задачата от демото преименува една колона.
"""

TRADES = [
    {"date": "2026-11-23", "count": 3, "net": 12.40},
    {"date": "2026-11-24", "count": 2, "net": -4.10},
    {"date": "2026-11-25", "count": 4, "net": 7.85},
]


def main():
    lines = [
        "| Дата | Демо сделки общо | Нетен резултат (USD) |",
        "|---|---|---|",
    ]
    for row in TRADES:
        lines.append(f"| {row['date']} | {row['count']} | {row['net']:.2f} |")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
