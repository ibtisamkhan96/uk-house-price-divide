"""The Great British House Price Divide: consulting-style visuals.

Builds static charts plus one vertical (540x960) animated GIF that walks
through the whole story, slide by slide, McKinsey-report style.
"""
import json

import imageio.v2 as imageio
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.collections import PolyCollection
from matplotlib.colors import LinearSegmentedColormap, LogNorm, Normalize
from matplotlib import cm

# ------------------------------------------------------------ design system
NAVY = "#051C2C"
BLUE = "#2251FF"
CYAN = "#00A9F4"
GREY = "#8C8C8C"
LIGHTGREY = "#D9D9D9"
PAPER = "#FFFFFF"
ACCENT = "#FF6E40"

plt.rcParams.update({
    "font.family": "Arial",
    "text.color": NAVY,
    "axes.edgecolor": LIGHTGREY,
    "axes.labelcolor": NAVY,
    "xtick.color": GREY,
    "ytick.color": GREY,
    "figure.facecolor": PAPER,
    "axes.facecolor": PAPER,
})

PRICE_CMAP = LinearSegmentedColormap.from_list(
    "price", ["#E8F1FA", "#9CC3E5", "#2251FF", "#0A1F61"])
GROWTH_CMAP = LinearSegmentedColormap.from_list(
    "growth", ["#F2F2F2", "#FFD0A8", "#FF6E40", "#B71C1C"])

W, H, DPI = 5.4, 9.6, 100  # 540 x 960 vertical canvas

# ------------------------------------------------------------ data
df = pd.read_csv("data/uk_hpi_full.csv",
                 usecols=["Date", "RegionName", "AreaCode", "AveragePrice"],
                 parse_dates=["Date"], dayfirst=True)

REGIONS = ["North East", "North West", "Yorkshire and The Humber",
           "East Midlands", "West Midlands Region", "East of England",
           "London", "South East", "South West",
           "Wales", "Scotland", "Northern Ireland"]
SHORT = {"West Midlands Region": "West Midlands",
         "Yorkshire and The Humber": "Yorkshire"}

reg = (df[df.RegionName.isin(REGIONS)]
       .pivot_table(index="Date", columns="RegionName", values="AveragePrice"))
reg = reg[reg.index >= "1995-01-01"]

la = df[df.AreaCode.str.match(r"^(E0[6-9]|W06|S12|N09)")]
la_px = la.pivot_table(index="Date", columns="AreaCode", values="AveragePrice")
la_names = la.drop_duplicates("AreaCode").set_index("AreaCode")["RegionName"]

LATEST = la_px.index.max()  # 2025-04

# ONS ASHE 2024: median full-time gross annual pay by region (GBP)
EARNINGS_2024 = {
    "North East": 34210, "North West": 36082, "Yorkshire and The Humber": 34955,
    "East Midlands": 35206, "West Midlands Region": 35609,
    "East of England": 38059, "London": 47455, "South East": 39038,
    "South West": 35037, "Wales": 34371, "Scotland": 38315,
    "Northern Ireland": 34287,
}

# ------------------------------------------------------------ geometry
gj = json.load(open("data/la_boundaries.geojson"))
SHAPES = {}  # code -> list of rings (Nx2 arrays)
for f in gj["features"]:
    code = f["properties"]["LAD24CD"]
    geom, rings = f["geometry"], []
    polys = geom["coordinates"] if geom["type"] == "MultiPolygon" else [geom["coordinates"]]
    for poly in polys:
        rings.append(np.asarray(poly[0]))
    SHAPES[code] = rings


def draw_map(ax, values, cmap, norm, missing=LIGHTGREY):
    verts, colors = [], []
    for code, rings in SHAPES.items():
        v = values.get(code, np.nan)
        c = missing if pd.isna(v) else cmap(norm(v))
        for r in rings:
            verts.append(r)
            colors.append(c)
    ax.add_collection(PolyCollection(verts, facecolors=colors,
                                     edgecolors="white", linewidths=0.15))
    ax.set_xlim(-8.4, 2.1)
    ax.set_ylim(49.8, 59.5)
    ax.set_aspect(1.65)
    ax.axis("off")


def fig_to_frame(fig):
    fig.canvas.draw()
    a = np.asarray(fig.canvas.buffer_rgba())[..., :3].copy()
    plt.close(fig)
    return a


def new_canvas():
    fig = plt.figure(figsize=(W, H), dpi=DPI)
    return fig


def chrome(fig, kicker, title, sub=None):
    fig.text(0.07, 0.955, kicker.upper(), fontsize=8.5, color=BLUE,
             fontweight="bold")
    fig.text(0.07, 0.895, title, fontsize=16.5, fontweight="bold", va="top",
             linespacing=1.25)
    if sub:
        fig.text(0.07, 0.80, sub, fontsize=9, color=GREY, va="top",
                 linespacing=1.35)
    fig.text(0.07, 0.022,
             "Source: HM Land Registry UK House Price Index (Apr 2025); ONS ASHE 2024",
             fontsize=6.2, color=GREY)
    fig.text(0.93, 0.022, "Ibtisam Ahmed Khan", fontsize=6.2, color=GREY,
             ha="right")


frames = []

# ===================================================== S1 - title slide
lon_now = reg["London"].iloc[-1]
for t in np.linspace(0, 1, 7) ** 2:
    fig = new_canvas()
    fig.patch.set_facecolor(NAVY)
    fig.text(0.08, 0.84, "THE GREAT BRITISH", fontsize=21, color="white",
             fontweight="bold")
    fig.text(0.08, 0.79, "HOUSE PRICE DIVIDE", fontsize=21, color=CYAN,
             fontweight="bold")
    fig.text(0.08, 0.72, "30 years of HM Land Registry data,\n"
             "361 local authorities, one widening gap", fontsize=10.5,
             color="#B8C7D9", linespacing=1.5)
    fig.text(0.08, 0.47, f"£{lon_now * t:,.0f}", fontsize=34,
             color="white", fontweight="bold")
    fig.text(0.08, 0.42, "average London home, April 2025", fontsize=10,
             color="#B8C7D9")
    fig.text(0.08, 0.30, f"£{reg['North East'].iloc[-1] * t:,.0f}",
             fontsize=24, color=ACCENT, fontweight="bold")
    fig.text(0.08, 0.26, "the same home in the North East", fontsize=10,
             color="#B8C7D9")
    fig.text(0.08, 0.06, "Data analysis by Ibtisam Ahmed Khan", fontsize=8,
             color="#6E859E")
    frames.append(fig_to_frame(fig))
frames += [frames[-1]] * 3

# ===================================================== S2 - regional lines
years = list(range(1996, 2026))
for y in years:
    fig = new_canvas()
    chrome(fig, "1 / Price trajectories",
           "London left the rest of the\ncountry behind",
           "Average price by region, 1995-2025")
    ax = fig.add_axes([0.13, 0.10, 0.74, 0.62])
    cut = reg[reg.index <= f"{y}-12-31"]
    for r in REGIONS:
        focus = r in ("London", "North East")
        ax.plot(cut.index, cut[r] / 1000,
                color=BLUE if r == "London" else ACCENT if r == "North East"
                else LIGHTGREY,
                lw=2.4 if focus else 1.0, zorder=3 if focus else 2)
    for r, c in [("London", BLUE), ("North East", ACCENT)]:
        ax.annotate(f"{SHORT.get(r, r)}  £{cut[r].iloc[-1]/1000:,.0f}k",
                    (cut.index[-1], cut[r].iloc[-1] / 1000),
                    textcoords="offset points", xytext=(6, 0), fontsize=8.5,
                    color=c, fontweight="bold")
    ax.set_xlim(pd.Timestamp("1995-01-01"), pd.Timestamp("2031-06-01"))
    ax.set_ylim(0, 620)
    ax.set_ylabel("Average price (GBP thousands)", fontsize=8)
    ax.tick_params(labelsize=8)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.text(0.03, 0.93, str(y), transform=ax.transAxes, fontsize=20,
            color=LIGHTGREY, fontweight="bold")
    frames.append(fig_to_frame(fig))
frames += [frames[-1]] * 4

# ===================================================== S3 - map evolution
norm_price = LogNorm(vmin=40_000, vmax=700_000)
map_years = [1996, 2000, 2004, 2008, 2012, 2016, 2020, 2025]
for y in map_years:
    dt = la_px.index[la_px.index <= f"{y}-12-31"].max()
    vals = la_px.loc[dt].dropna().to_dict()
    fig = new_canvas()
    chrome(fig, "2 / The map view",
           "Watch the South East\ncatch fire",
           "Average price by local authority")
    ax = fig.add_axes([0.02, 0.06, 0.96, 0.66])
    draw_map(ax, vals, PRICE_CMAP, norm_price)
    fig.text(0.78, 0.66, str(y), fontsize=26, fontweight="bold", color=BLUE)
    # legend
    sm = cm.ScalarMappable(norm=norm_price, cmap=PRICE_CMAP)
    cax = fig.add_axes([0.10, 0.085, 0.30, 0.012])
    cb = fig.colorbar(sm, cax=cax, orientation="horizontal")
    cb.set_ticks([50_000, 150_000, 400_000])
    cb.set_ticklabels(["£50k", "£150k", "£400k"])
    cb.ax.tick_params(labelsize=7, color=GREY)
    cb.ax.minorticks_off()
    cb.outline.set_visible(False)
    frames.extend([fig_to_frame(fig)] * 2)
frames += [frames[-1]] * 2

# ===================================================== S4 - hotspot map
g10 = (la_px.loc[LATEST] / la_px.loc["2015-04-01"] - 1) * 100
g10 = g10.dropna()
top5 = g10.nlargest(5)
norm_g = Normalize(vmin=20, vmax=100)
fig = new_canvas()
chrome(fig, "3 / Growth hotspots",
       "The last decade belonged\nto the unfashionable places",
       "Price growth by local authority, 2015-2025 (%)")
ax = fig.add_axes([0.02, 0.06, 0.96, 0.66])
draw_map(ax, g10.to_dict(), GROWTH_CMAP, norm_g)
ty = 0.69
for code, v in top5.items():
    fig.text(0.60, ty, f"{la_names[code]}", fontsize=8.5, fontweight="bold")
    fig.text(0.96, ty, f"+{v:.0f}%", fontsize=8.5, color=ACCENT,
             fontweight="bold", ha="right")
    ty -= 0.025
sm = cm.ScalarMappable(norm=norm_g, cmap=GROWTH_CMAP)
cax = fig.add_axes([0.10, 0.085, 0.30, 0.012])
cb = fig.colorbar(sm, cax=cax, orientation="horizontal")
cb.set_ticks([20, 60, 100])
cb.set_ticklabels(["+20%", "+60%", "+100%"])
cb.ax.tick_params(labelsize=7, color=GREY)
cb.ax.minorticks_off()
cb.outline.set_visible(False)
frames.extend([fig_to_frame(fig)] * 6)

# ===================================================== S5 - affordability
ratio = {r: reg[r].iloc[-1] / EARNINGS_2024[r] for r in REGIONS}
order = sorted(ratio, key=ratio.get)
for t in np.linspace(0.15, 1, 8):
    fig = new_canvas()
    chrome(fig, "4 / Affordability",
           "How many years of salary\nbuys a home?",
           "Average price vs median full-time earnings")
    ax = fig.add_axes([0.30, 0.10, 0.60, 0.62])
    vals = [ratio[r] * t for r in order]
    cols = [BLUE if r == "London" else ACCENT if ratio[r] == min(ratio.values())
            else LIGHTGREY for r in order]
    ax.barh([SHORT.get(r, r) for r in order], vals, color=cols, height=0.62)
    for i, r in enumerate(order):
        ax.text(vals[i] + 0.15, i, f"{ratio[r] * t:.1f}", va="center",
                fontsize=8, fontweight="bold",
                color=BLUE if r == "London" else NAVY)
    ax.set_xlim(0, 13.5)
    ax.tick_params(labelsize=8)
    ax.set_xlabel("Years of gross salary", fontsize=8)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    frames.append(fig_to_frame(fig))
frames += [frames[-1]] * 5

# ===================================================== S6 - closing
ne_g = g10[[c for c in g10.index if la_names[c]]].copy()
fig = new_canvas()
fig.patch.set_facecolor(NAVY)
fig.text(0.08, 0.86, "THREE TAKEAWAYS", fontsize=15, color=CYAN,
         fontweight="bold")
items = [
    (f"{reg['London'].iloc[-1] / reg['North East'].iloc[-1]:.1f}x",
     "a London home costs nearly 3.5 times\na North East home"),
    (f"{ratio['London']:.0f} years",
     "of median London salary to buy\nthe average London home"),
    (f"+{top5.iloc[0]:.0f}%",
     f"decade price growth in {la_names[top5.index[0]]},\nthe UK's hottest market"),
]
y = 0.72
for big, small in items:
    fig.text(0.08, y, big, fontsize=27, color="white", fontweight="bold")
    fig.text(0.08, y - 0.055, small, fontsize=10, color="#B8C7D9",
             linespacing=1.45)
    y -= 0.20
fig.text(0.08, 0.10, "Full analysis, code and data on GitHub",
         fontsize=9.5, color=CYAN)
fig.text(0.08, 0.065, "Ibtisam Ahmed Khan", fontsize=9, color="#6E859E")
frames.extend([fig_to_frame(fig)] * 8)

# ===================================================== export
imageio.mimsave("gifs/house_price_divide_story.gif", frames, fps=3, loop=0)
print("GIF frames:", len(frames))

try:
    imageio.mimsave("gifs/house_price_divide_story.mp4", frames, fps=3)
    print("MP4 written")
except Exception as e:
    print("MP4 skipped:", e)

# ------------------------------------------------ static charts (hi-res)
plt.rcParams["figure.dpi"] = 150

fig, ax = plt.subplots(figsize=(10, 6))
for r in REGIONS:
    focus = r in ("London", "North East")
    ax.plot(reg.index, reg[r] / 1000,
            color=BLUE if r == "London" else ACCENT if r == "North East"
            else LIGHTGREY, lw=2.4 if focus else 1.0)
    ax.annotate(SHORT.get(r, r), (reg.index[-1], reg[r].iloc[-1] / 1000),
                textcoords="offset points", xytext=(6, 0), fontsize=7,
                color=BLUE if r == "London" else ACCENT if r == "North East"
                else GREY)
ax.set_title("Average house price by UK region, 1995-2025 (GBP thousands)",
             fontweight="bold", loc="left")
for s in ("top", "right"):
    ax.spines[s].set_visible(False)
fig.tight_layout()
fig.savefig("charts/01_regional_prices.png", bbox_inches="tight")
plt.close(fig)

for fname, vals, cmap, norm, title in [
    ("02_price_map.png", la_px.loc[LATEST].dropna().to_dict(), PRICE_CMAP,
     norm_price, "Average price by local authority, April 2025"),
    ("03_growth_hotspots.png", g10.to_dict(), GROWTH_CMAP, norm_g,
     "Price growth 2015-2025 (%) by local authority"),
]:
    fig, ax = plt.subplots(figsize=(7, 9))
    draw_map(ax, vals, cmap, norm)
    ax.set_title(title, fontweight="bold", loc="left")
    sm = cm.ScalarMappable(norm=norm, cmap=cmap)
    cb = fig.colorbar(sm, ax=ax, shrink=0.5, location="bottom", pad=0.02)
    cb.ax.minorticks_off()
    fig.tight_layout()
    fig.savefig(f"charts/{fname}", bbox_inches="tight")
    plt.close(fig)

fig, ax = plt.subplots(figsize=(9, 6))
vals = [ratio[r] for r in order]
cols = [BLUE if r == "London" else LIGHTGREY for r in order]
ax.barh([SHORT.get(r, r) for r in order], vals, color=cols)
for i, r in enumerate(order):
    ax.text(vals[i] + 0.1, i, f"{ratio[r]:.1f}", va="center", fontsize=9,
            fontweight="bold")
ax.set_title("Years of median full-time salary to buy the average home",
             fontweight="bold", loc="left")
for s in ("top", "right"):
    ax.spines[s].set_visible(False)
fig.tight_layout()
fig.savefig("charts/04_affordability.png", bbox_inches="tight")
plt.close(fig)

# ------------------------------------------------ headline numbers
print("\nLondon 2025:", f"{lon_now:,.0f}")
print("NE 2025:", f"{reg['North East'].iloc[-1]:,.0f}")
print("London/NE ratio:", round(reg['London'].iloc[-1] / reg['North East'].iloc[-1], 2))
print("London affordability:", round(ratio['London'], 1), "years")
print("Most affordable:", min(ratio, key=ratio.get), round(min(ratio.values()), 1))
print("\nTop 10-yr growth LAs:")
for c, v in top5.items():
    print(f"  {la_names[c]}: +{v:.0f}%")
print("\nUK 1995 -> 2025:",
      f"{df[(df.RegionName=='United Kingdom') & (df.Date=='1995-04-01')].AveragePrice.iloc[0]:,.0f}",
      "->", f"{df[(df.RegionName=='United Kingdom') & (df.Date==LATEST)].AveragePrice.iloc[0]:,.0f}")
