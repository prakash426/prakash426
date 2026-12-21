"""Render the trailing six months from GitHub's anonymous public calendar."""
import calendar
import sys
from datetime import date, timedelta
from html.parser import HTMLParser
from pathlib import Path
from urllib.request import urlopen


class Calendar(HTMLParser):
    def __init__(self):
        super().__init__()
        self.days = {}
        self.counts = {}
        self.tooltip = None

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "td" and "data-date" in attrs:
            self.days[attrs["id"]] = date.fromisoformat(attrs["data-date"])
        if tag == "tool-tip":
            self.tooltip = attrs.get("for")

    def handle_data(self, data):
        if self.tooltip and "contribution" in data:
            value = data.split()[0]
            self.counts[self.tooltip] = 0 if value == "No" else int(value.replace(",", ""))

    def handle_endtag(self, tag):
        if tag == "tool-tip":
            self.tooltip = None


def render(days):
    end = max(days)
    month_index = end.year * 12 + end.month - 7
    year, month = divmod(month_index, 12)
    start = date(year, month + 1, min(end.day, calendar.monthrange(year, month + 1)[1])) + timedelta(days=1)
    values = [days[start + timedelta(days=n)] for n in range((end - start).days + 1)]
    peak = max(values)
    body = []
    for i, count in enumerate(values):
        week, day = divmod(i, 7)
        x = 96 + week * 25 - day * 9
        y = 147 + day * 7 + week * 1.6
        h = 2 + (count / max(1, peak)) ** .72 * 64
        top, left, right = ('#ffa07b', '#ba5776', '#843e70') if count == peak and peak else ('#b3afff', '#7869b8', '#514479') if count else ('#45415d', '#35314b', '#29263d')
        windows = ''.join(
            f'<rect x="{column}" y="{-floor + (column + 9) * .42:.1f}" width="1.6" height="2.4" fill="#ffe3ba"/>'
            for floor in range(6, int(h) - 3, 7)
            for column in (-7, -4)
        )
        delay = week * 28 + day * 32
        body.append(f'<g transform="translate({x} {y:.1f})"><title>{start + timedelta(days=i)}: {count}</title><g class="building" style="animation-delay:{delay}ms"><path fill="{left}" d="M-9 {-h}l9 4v{h}l-9 -4z"/><path fill="{right}" d="M0 {4-h}l9 -4v{h}l-9 4z"/><path fill="{top}" d="M-9 {-h}l9 -4 9 4 -9 4z"/>{windows}</g></g>')
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 290">
<style>@media(prefers-reduced-motion:no-preference){{.building{{transform-origin:0 0;animation:rise .82s cubic-bezier(.22,.8,.3,1) both}}@keyframes rise{{from{{transform:scaleY(0)}}to{{transform:scaleY(1)}}}}}}</style><title>Six months of public contributions</title><rect width="800" height="290" rx="16" fill="#191629"/>
<g font-family="system-ui,sans-serif" fill="#fff0dc"><text x="30" y="43" font-size="29" font-weight="700">Contribution skyline</text><text x="30" y="69" font-size="17">{start:%b %d, %Y} to {end:%b %d, %Y}</text><text x="766" y="43" text-anchor="end" font-size="28">{sum(values):,}</text><text x="766" y="67" text-anchor="end" font-size="16">contributions</text></g>
{''.join(body)}
<text x="30" y="265" font-family="monospace" font-size="16" fill="#d9c9e2">One tower per day · Tallest day: {peak} contributions</text></svg>'''


if __name__ == "__main__":
    source = Path(sys.argv[1]).read_text() if len(sys.argv) > 1 else urlopen(
        "https://github.com/users/prakash426/contributions", timeout=30
    ).read().decode()
    parser = Calendar()
    parser.feed(source)
    svg = render({day: parser.counts[key] for key, day in parser.days.items()})
    Path("assets/activity.svg").write_text(svg)
