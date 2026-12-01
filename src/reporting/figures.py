from PIL import Image, ImageDraw, ImageFont


INK = "#172033"
MUTED = "#64748B"
GRID = "#E2E8F0"
BLUE = "#315BA8"
GREEN = "#147D69"


def font(size, bold=False):
    candidates = [
        "arialbd.ttf" if bold else "arial.ttf",
        "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf",
    ]

    for name in candidates:
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            continue

    return ImageFont.load_default()


def canvas(title, subtitle):
    image = Image.new("RGB", (1400, 560), "#FFFFFF")
    draw = ImageDraw.Draw(image)

    draw.text((36, 20), title, font=font(31, True), fill=INK)
    draw.text((36, 63), subtitle, font=font(20), fill=MUTED)

    return image, draw


def profit_bars(products, path):
    data = products.nlargest(5, "Gross_Profit")

    image, draw = canvas(
        "Leading products by gross profit",
        "Five highest contributors | Historical financial data",
    )

    maximum = max(float(data["Gross_Profit"].max()), 1)

    for index, (_, row) in enumerate(data.iterrows()):
        y = 124 + index * 79
        name = str(row["Product Name"])
        name = name.replace("Wonka Bar - ", "")

        value = float(row["Gross_Profit"])
        width = max(0, int(value / maximum * 660))

        draw.text(
            (36, y + 9),
            name,
            font=font(21),
            fill=INK,
        )

        draw.rounded_rectangle(
            (500, y, 1160, y + 48),
            radius=7,
            fill="#F1F5F9",
        )

        if width:
            draw.rounded_rectangle(
                (500, y, 500 + width, y + 48),
                radius=7,
                fill=BLUE,
            )

        draw.text(
            (1180, y + 9),
            f"{value:,.2f}",
            font=font(21, True),
            fill=INK,
        )

    image.save(path)


def margin_line(monthly, path):
    values = monthly["Gross Margin (%)"].astype(float).tolist()
    labels = monthly["Period"].tolist()

    image, draw = canvas(
        "Monthly gross margin",
        "Revenue-weighted margin | Order-date periods",
    )

    left, right = 120, 1340
    top, bottom = 135, 460

    low = min(values) - 0.3
    high = max(values) + 0.3

    def y_position(value):
        return bottom - (value - low) / (high - low) * (bottom - top)

    for step in range(5):
        value = low + (high - low) * step / 4
        y = y_position(value)

        draw.line((left, y, right, y), fill=GRID, width=2)
        draw.text(
            (28, y - 10),
            f"{value:.1f}%",
            font=font(20),
            fill=MUTED,
        )

    points = []

    for index, value in enumerate(values):
        x = left + (right - left) * index / max(len(values) - 1, 1)
        y = y_position(value)
        points.append((x, y))

        if index % 6 == 0 or index == len(values) - 1:
            draw.text(
                (x - 42, bottom + 25),
                str(labels[index]),
                font=font(17),
                fill=MUTED,
            )

    if len(points) > 1:
        draw.line(points, fill=GREEN, width=5)

    for x, y in points:
        draw.ellipse(
            (x - 5, y - 5, x + 5, y + 5),
            fill=GREEN,
        )

    image.save(path)


def pareto_lines(revenue, profit, path):
    image, draw = canvas(
        "Cumulative portfolio concentration",
        "Revenue and positive gross-profit shares",
    )

    left, right = 120, 1340
    top, bottom = 135, 430

    def point(index, value, count):
        x = left + (right - left) * index / max(count - 1, 1)
        y = bottom - value / 100 * (bottom - top)
        return x, y

    for value in [0, 25, 50, 75, 100]:
        _, y = point(0, value, 2)

        draw.line((left, y, right, y), fill=GRID, width=2)

        draw.text(
            (35, y - 10),
            f"{value}%",
            font=font(20),
            fill=MUTED,
        )

    _, threshold_y = point(0, 80, 2)

    for x in range(left, right, 20):
        draw.line(
            (x, threshold_y, min(x + 10, right), threshold_y),
            fill="#B45309",
            width=3,
        )

    draw.text(
        (left + 12, threshold_y - 28),
        "80% threshold",
        font=font(18),
        fill="#92400E",
    )

    for table, color in [(revenue, BLUE), (profit, GREEN)]:
        values = table["Cumulative Contribution (%)"].tolist()

        points = [
            point(index, float(value), len(values))
            for index, value in enumerate(values)
        ]

        if len(points) > 1:
            draw.line(points, fill=color, width=5)

        for x, y in points:
            draw.ellipse(
                (x - 4, y - 4, x + 4, y + 4),
                fill=color,
            )

    count = len(revenue)

    for index in range(count):
        x, _ = point(index, 0, count)

        draw.text(
            (x - 6, bottom + 16),
            str(index + 1),
            font=font(18),
            fill=MUTED,
        )

    draw.text((120, 500), "Products ranked independently", font=font(20), fill=MUTED)

    draw.rectangle((750, 501, 775, 522), fill=BLUE)
    draw.text((785, 500), "Revenue", font=font(20), fill=INK)

    draw.rectangle((990, 501, 1015, 522), fill=GREEN)
    draw.text((1025, 500), "Gross profit", font=font(20), fill=INK)

    image.save(path)


def create_figures(products, monthly, revenue, profit, folder):
    folder.mkdir(parents=True, exist_ok=True)

    paths = {
        "products": folder / "product_profit.png",
        "margin": folder / "monthly_margin.png",
        "pareto": folder / "portfolio_concentration.png",
    }

    profit_bars(products, paths["products"])
    margin_line(monthly, paths["margin"])
    pareto_lines(revenue, profit, paths["pareto"])

    return paths