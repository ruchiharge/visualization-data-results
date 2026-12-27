from base64 import b64encode
from io import StringIO
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import pandas as pd


FOLDER = Path(__file__).resolve().parent
DATA_FILE = FOLDER / "sanfrancisco_incidents_summer_2014.csv"
OUTPUT_FILE = FOLDER / "crimeanalytics_submission.html"
PERIODS = ["Overnight", "Morning", "Afternoon", "Evening"]
COLORS = {"all": "#557b8c", "robbery": "#d76b50"}


def chart_image(figure):
    image = StringIO()
    figure.savefig(image, format="svg", bbox_inches="tight", metadata={"Date": None})
    plt.close(figure)
    encoded = b64encode(image.getvalue().encode("utf-8")).decode("ascii")
    return "data:image/svg+xml;base64," + encoded


def main():
    incidents = pd.read_csv(DATA_FILE)
    incidents["occurred"] = pd.to_datetime(
        incidents["Date"] + " " + incidents["Time"],
        format="%m/%d/%Y %H:%M",
    )
    hour = incidents["occurred"].dt.hour
    incidents["period"] = pd.cut(
        hour,
        bins=[-1, 5, 11, 17, 23],
        labels=PERIODS,
    )
    robberies = incidents[incidents["Category"] == "ROBBERY"]

    hourly = robberies.groupby(robberies["occurred"].dt.hour).size()
    hourly = hourly.reindex(range(24), fill_value=0)
    colors = [
        COLORS["robbery"] if value in (0, 1, 2, 22, 23) else COLORS["all"]
        for value in hourly.index
    ]

    figure, axis = plt.subplots(figsize=(9, 3.5))
    axis.bar(hourly.index, hourly.values, color=colors, width=0.75)
    axis.set(xticks=range(0, 24, 3), xlabel="Hour of day", ylabel="Robbery records")
    axis.set_axisbelow(True)
    axis.grid(axis="y", color="#dddddd", linewidth=0.7)
    axis.spines[["top", "right"]].set_visible(False)
    hour_chart = chart_image(figure)

    all_share = incidents["period"].value_counts().reindex(PERIODS, fill_value=0)
    robbery_share = robberies["period"].value_counts().reindex(PERIODS, fill_value=0)
    all_share = all_share / len(incidents) * 100
    robbery_share = robbery_share / len(robberies) * 100

    figure, axis = plt.subplots(figsize=(9, 3.5))
    y = range(len(PERIODS))
    height = 0.35
    axis.barh(
        [value - height / 2 for value in y],
        all_share,
        height,
        color=COLORS["all"],
        label="All incident records",
    )
    axis.barh(
        [value + height / 2 for value in y],
        robbery_share,
        height,
        color=COLORS["robbery"],
        label="Robbery records",
    )
    axis.set(yticks=list(y), yticklabels=PERIODS, xlabel="Share of records (%)", xlim=(0, 42))
    axis.invert_yaxis()
    axis.legend(frameon=False, loc="lower right")
    axis.set_axisbelow(True)
    axis.grid(axis="x", color="#dddddd", linewidth=0.7)
    axis.spines[["top", "right", "left"]].set_visible(False)
    for positions, values in (
        ([value - height / 2 for value in y], all_share),
        ([value + height / 2 for value in y], robbery_share),
    ):
        for position, value in zip(positions, values):
            axis.text(value + 0.5, position, f"{value:.1f}%", va="center", fontsize=9)
    share_chart = chart_image(figure)

    monthly_counts = pd.crosstab(
        robberies["occurred"].dt.month,
        robberies["period"],
    ).reindex(index=[6, 7, 8], columns=PERIODS, fill_value=0)
    monthly_share = monthly_counts.div(monthly_counts.sum(axis=1), axis=0) * 100

    figure, axis = plt.subplots(figsize=(8.5, 3))
    image = axis.imshow(monthly_share, cmap="Blues", aspect="auto", vmin=0, vmax=45)
    axis.set(
        xticks=range(len(PERIODS)),
        xticklabels=PERIODS,
        yticks=range(3),
        yticklabels=["June", "July", "August"],
    )
    for row in range(3):
        for column in range(len(PERIODS)):
            share = monthly_share.iloc[row, column]
            count = monthly_counts.iloc[row, column]
            text_color = "white" if share >= 32 else "#222222"
            axis.text(
                column,
                row,
                f"{share:.1f}%\n{count} records",
                ha="center",
                va="center",
                color=text_color,
                fontsize=9,
            )
    figure.colorbar(image, ax=axis, label="Share of monthly robberies (%)", pad=0.03)
    axis.tick_params(length=0)
    axis.spines[:].set_visible(False)
    monthly_chart = chart_image(figure)
    overnight_by_month = ", ".join(
        f"{value:.1f}%" for value in monthly_share["Overnight"]
    )

    overnight_all = all_share["Overnight"]
    overnight_robberies = robbery_share["Overnight"]
    html = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>San Francisco robberies by hour, Summer 2014</title>
<style>
body {{ max-width: 850px; margin: 40px auto; padding: 0 22px; color: #222; font: 17px/1.6 Georgia, serif; }}
h1 {{ font-size: 2.4em; line-height: 1.15; }}
h2 {{ margin-top: 38px; font-size: 1.45em; }}
img {{ display: block; width: 100%; height: auto; }}
figure {{ margin: 18px 0; }}
figcaption, .note {{ color: #555; font: 14px/1.5 Arial, sans-serif; }}
.finding {{ font-size: 1.15em; }}
@media print {{ body {{ margin: 0 auto; }} }}
</style>
</head>
<body>
<h1>When were robberies reported in San Francisco?</h1>
<p class="finding">In the Summer 2014 incident records, 80 of 308 robberies (26%) were recorded between midnight and 5:59 a.m. That is about twice the overnight share of all incident records ({overnight_all:.1f}%).</p>

<h2>Robberies by hour</h2>
<p>Reports peak at 11 p.m. and are also elevated around midnight and the early morning.</p>
<figure>
  <img src="{hour_chart}" alt="Bar chart of robbery records by hour. The highest count is 22 at 11 p.m.">
  <figcaption>Robbery records for each hour of the day. The highlighted bars mark 10 p.m. through 2 a.m.</figcaption>
</figure>

<h2>How the timing compares</h2>
<p>Overnight makes up {overnight_robberies:.1f}% of robbery records, compared with {overnight_all:.1f}% of all incident records. Morning and afternoon account for a smaller share of robberies than of the full dataset.</p>
<figure>
  <img src="{share_chart}" alt="Paired horizontal bars compare each time period's share of all incident records with its share of robbery records.">
  <figcaption>Each bar shows the percentage of that group’s records in a six-hour period.</figcaption>
</figure>

<h2>The pattern holds across the summer</h2>
<p>Overnight robberies made up {overnight_by_month} of the records in June, July, and August, respectively.</p>
<figure>
  <img src="{monthly_chart}" alt="Heatmap showing the percentage and count of robbery records in each time period for June, July, and August.">
  <figcaption>Each cell shows the period’s share of that month’s robbery records and the number of records.</figcaption>
</figure>

<p class="note">I used the Date, Time, and Category fields in the supplied San Francisco CSV. “Overnight” means 00:00-05:59; the other periods are 06:00-11:59, 12:00-17:59, and 18:00-23:59. The file contains {len(incidents):,} incident records. These are reported-record counts, not crime rates: the data does not show how many people were present or at risk at each hour.</p>
</body>
</html>
"""
    OUTPUT_FILE.write_text(html, encoding="utf-8")
    print(f"Created {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
