"""Draw a short animation of the profile owner's public GitHub activity."""

from collections import Counter
from datetime import datetime, timedelta, timezone

from PIL import Image, ImageDraw, ImageFont

from update_profile import OWNER, ROOT, fetch


DAYS = 28
SIZES = (10, 15, 17, 25)
FONTS = {size: ImageFont.load_default(size=size) for size in SIZES}
COLORS = {"PushEvent": "#55dacf", "PullRequestEvent": "#f4af6f"}
MUTED = "#adbecb"


def daily_activity(days):
    counts = Counter()
    for page in range(1, 4):
        events = fetch(f"/users/{OWNER}/events/public", per_page=100, page=page)
        for event in events:
            day = datetime.fromisoformat(event["created_at"]).date()
            kind = event["type"]
            if (
                event["public"] and kind in COLORS and days[0] <= day <= days[-1]
                and event["repo"]["name"].casefold() != f"{OWNER}/{OWNER}".casefold()
            ):
                counts[day, kind] += 1
        if len(events) < 100:
            break
    return counts


def draw_frame(days, counts, visible_days):
    image = Image.new("RGB", (900, 238), "#0c1820")
    draw = ImageDraw.Draw(image)
    draw.rounded_rectangle((1, 1, 898, 236), radius=16, fill="#111f29", outline="#304958")

    for number in range(4):
        offset = 15 * number
        y = 16 + offset
        x = 732 + offset
        draw.line([(x, y), (x + 31, y), (x + 49, y + 18), (887, y + 18)], fill="#28434b", width=2)
        draw.ellipse((x - 3, y - 3, x + 3, y + 3), outline="#47666e")

    draw.text((28, 17), "Public GitHub activity", fill="#edf5f8", font=FONTS[25])
    window = f"{days[0]:%d %b} to {days[-1]:%d %b %Y} (UTC)"
    draw.text((29, 55), window, fill=MUTED, font=FONTS[15])
    for x, label, kind in [(290, "Pushes", "PushEvent"), (436, "Pull request events", "PullRequestEvent")]:
        total = sum(counts[day, kind] for day in days[:visible_days])
        draw.rounded_rectangle((x, 54, x + 12, 66), radius=3, fill=COLORS[kind])
        draw.text((x + 21, 51), f"{total} {label}", fill="#edf5f8", font=FONTS[17])

    x_start, step, baseline, max_height = 44, 30, 188, 94
    totals = [sum(counts[day, kind] for kind in COLORS) for day in days]
    scale = max_height / max(1, max(totals))
    for y in (baseline - max_height, baseline - max_height // 2, baseline):
        draw.line((28, y, 872, y), fill="#28404d")
    if visible_days < DAYS:
        cursor = x_start + (visible_days - 1) * step
        draw.line((28, baseline, cursor, baseline), fill="#4c8f89", width=2)
        draw.ellipse((cursor - 4, baseline - 4, cursor + 4, baseline + 4), outline="#a6f5ea", width=2)
    for index, day in enumerate(days):
        x = x_start + index * step
        draw.ellipse((x - 2, baseline - 2, x + 2, baseline + 2), fill="#56717e")
        if index % 7 == 0 or index == DAYS - 1:
            draw.text((x, 207), f"{day:%d %b}", anchor="mt", fill=MUTED, font=FONTS[10])
        if index >= visible_days:
            continue
        bottom = baseline
        for kind, color in COLORS.items():
            count = counts[day, kind]
            if count:
                top = bottom - max(4, round(count * scale))
                draw.rounded_rectangle((x - 7, top, x + 7, bottom), radius=3, fill=color)
                bottom = top - 2
        if totals[index]:
            draw.text((x, bottom - 4), str(totals[index]), anchor="mb", fill=MUTED, font=FONTS[10])

    if not any(totals):
        draw.text((450, 139), "No public push or pull request events in this window", anchor="mm", fill=MUTED, font=FONTS[17])
    return image


def main():
    end = datetime.now(timezone.utc).date()
    days = [end - timedelta(days=offset) for offset in range(DAYS - 1, -1, -1)]
    counts = daily_activity(days)
    static = draw_frame(days, counts, DAYS)
    frames = [draw_frame(days, counts, visible) for visible in range(4, DAYS, 4)] if counts else []
    frames.append(static)
    assets = ROOT / "assets"
    static.save(assets / "public-activity.png", optimize=True)
    frames[0].save(
        assets / "public-activity.gif", save_all=True, append_images=frames[1:],
        duration=[130] * (len(frames) - 1) + [1700], optimize=True,
    )


if __name__ == "__main__":
    main()
