"""
=====================================================
  Spotify Global Trends — Interactive Dash Dashboard
  Run: python spotify_dashboard.py
  Open: http://127.0.0.1:8050
=====================================================
"""

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from dash import Dash, dcc, html, Input, Output
import plotly.io as pio

# ─── Load & Prepare Data ──────────────────────────────────────────────────────
df = pd.read_csv("spotify_global_trends.csv")
df["streams_M"] = (df["streams"] / 1_000_000).round(2)

# Pre-computed summaries
top_artists   = df["artist_name"].value_counts().head(10).reset_index()
top_artists.columns = ["artist", "tracks"]

genre_counts  = df["genre"].value_counts().head(10).reset_index()
genre_counts.columns = ["genre", "count"]

country_counts = df["country"].value_counts().head(8).reset_index()
country_counts.columns = ["country", "count"]

genre_avg_streams = (
    df.groupby("genre")["streams"].mean()
    .sort_values(ascending=False).head(10).reset_index()
)
genre_avg_streams.columns = ["genre", "avg_streams"]
genre_avg_streams["avg_streams_M"] = (genre_avg_streams["avg_streams"] / 1_000_000).round(2)

trend_counts    = df["trend"].value_counts().reset_index()
trend_counts.columns = ["trend", "count"]

longevity_counts = df["longevity"].value_counts().reset_index()
longevity_counts.columns = ["longevity", "count"]

# ─── Color Palette ────────────────────────────────────────────────────────────
SPOTIFY_GREEN = "#1DB954"
DARK_BG       = "#121212"
CARD_BG       = "#1E1E1E"
TEXT_MAIN     = "#FFFFFF"
TEXT_MUTED    = "#B3B3B3"
ACCENT_BLUE   = "#3266AD"
ACCENT_CORAL  = "#D85A30"
ACCENT_TEAL   = "#1D9E75"
ACCENT_AMBER  = "#BA7517"
ACCENT_PURPLE = "#7F77DD"

GENRE_COLORS  = [ACCENT_BLUE, ACCENT_CORAL, ACCENT_TEAL, ACCENT_AMBER,
                 ACCENT_PURPLE, "#D4537E", "#639922", "#888780", "#E24B4A", "#FAC775"]

CHART_LAYOUT  = dict(
    paper_bgcolor=CARD_BG,
    plot_bgcolor=CARD_BG,
    font=dict(color=TEXT_MUTED, family="Trebuchet MS, sans-serif"),
    margin=dict(l=10, r=10, t=30, b=10),
    xaxis=dict(gridcolor="#333", zeroline=False),
    yaxis=dict(gridcolor="#333", zeroline=False),
)

# ─── Chart Builders ───────────────────────────────────────────────────────────

def make_artist_chart():
    fig = go.Figure(go.Bar(
        x=top_artists["tracks"],
        y=top_artists["artist"],
        orientation="h",
        marker_color=[SPOTIFY_GREEN if a == "BTS" else ACCENT_BLUE for a in top_artists["artist"]],
        text=top_artists["tracks"],
        textposition="outside",
        textfont=dict(color=TEXT_MUTED),
    ))
    fig.update_layout(**CHART_LAYOUT, title="Top 10 artists by track count",
                      title_font=dict(color=TEXT_MAIN, size=14),
                      yaxis=dict(autorange="reversed", gridcolor="#333", zeroline=False),
                      height=320)
    return fig


def make_genre_pie():
    fig = go.Figure(go.Pie(
        labels=genre_counts["genre"],
        values=genre_counts["count"],
        hole=0.55,
        marker=dict(colors=GENRE_COLORS, line=dict(color=DARK_BG, width=2)),
        textinfo="label+percent",
        textfont=dict(size=11),
    ))
    fig.update_layout(**CHART_LAYOUT, title="Genre distribution (top 10)",
                      title_font=dict(color=TEXT_MAIN, size=14),
                      legend=dict(font=dict(size=10, color=TEXT_MUTED)),
                      height=320)
    return fig


def make_top_tracks(n=15):
    top = df.nlargest(n, "streams").copy()
    top["label"] = top["track_name"].str[:28] + " – " + top["artist_name"].str[:15]
    top = top.sort_values("streams")
    colors = [SPOTIFY_GREEN if t == "Rising" else ACCENT_CORAL for t in top["trend"]]
    fig = go.Figure(go.Bar(
        x=top["streams_M"],
        y=top["label"],
        orientation="h",
        marker_color=colors,
        text=top["streams_M"].apply(lambda v: f"{v:.1f}M"),
        textposition="outside",
        textfont=dict(color=TEXT_MUTED, size=11),
    ))
    fig.update_layout(**CHART_LAYOUT,
                      title=f"Top {n} tracks by streams",
                      title_font=dict(color=TEXT_MAIN, size=14),
                      xaxis_title="Streams (millions)",
                      yaxis=dict(gridcolor="#333", zeroline=False),
                      height=520)
    return fig


def make_trend_chart():
    colors = [SPOTIFY_GREEN if t == "Rising" else "#888780" for t in trend_counts["trend"]]
    fig = go.Figure(go.Pie(
        labels=trend_counts["trend"],
        values=trend_counts["count"],
        hole=0.5,
        marker=dict(colors=colors, line=dict(color=DARK_BG, width=2)),
        textinfo="label+percent+value",
        textfont=dict(size=12),
    ))
    fig.update_layout(**CHART_LAYOUT, title="Trend direction",
                      title_font=dict(color=TEXT_MAIN, size=14),
                      showlegend=False, height=280)
    return fig


def make_longevity_chart():
    lon_colors = {"Evergreen": ACCENT_TEAL, "New": ACCENT_CORAL, "Stable Hit": ACCENT_AMBER}
    colors = [lon_colors.get(l, ACCENT_BLUE) for l in longevity_counts["longevity"]]
    fig = go.Figure(go.Pie(
        labels=longevity_counts["longevity"],
        values=longevity_counts["count"],
        hole=0.5,
        marker=dict(colors=colors, line=dict(color=DARK_BG, width=2)),
        textinfo="label+percent+value",
        textfont=dict(size=12),
    ))
    fig.update_layout(**CHART_LAYOUT, title="Track longevity",
                      title_font=dict(color=TEXT_MAIN, size=14),
                      showlegend=False, height=280)
    return fig


def make_country_chart():
    fig = go.Figure(go.Bar(
        x=country_counts["country"],
        y=country_counts["count"],
        marker_color=[SPOTIFY_GREEN if c == "US" else ACCENT_BLUE for c in country_counts["country"]],
        text=country_counts["count"],
        textposition="outside",
        textfont=dict(color=TEXT_MUTED),
    ))
    fig.update_layout(**CHART_LAYOUT, title="Tracks by artist origin country",
                      title_font=dict(color=TEXT_MAIN, size=14),
                      height=280)
    return fig


def make_genre_streams_chart():
    fig = go.Figure(go.Bar(
        x=genre_avg_streams["avg_streams_M"],
        y=genre_avg_streams["genre"],
        orientation="h",
        marker_color=[SPOTIFY_GREEN if g == "K-Pop" else ACCENT_BLUE
                      for g in genre_avg_streams["genre"]],
        text=genre_avg_streams["avg_streams_M"].apply(lambda v: f"{v:.2f}M"),
        textposition="outside",
        textfont=dict(color=TEXT_MUTED),
    ))
    fig.update_layout(**CHART_LAYOUT, title="Average streams per track by genre",
                      title_font=dict(color=TEXT_MAIN, size=14),
                      yaxis=dict(autorange="reversed", gridcolor="#333", zeroline=False),
                      height=350)
    return fig


def make_days_vs_streams():
    fig = px.scatter(
        df, x="days", y="streams_M", color="trend", size="viral_score",
        hover_data=["track_name", "artist_name", "genre"],
        color_discrete_map={"Rising": SPOTIFY_GREEN, "Falling": ACCENT_CORAL},
        labels={"days": "Days on chart", "streams_M": "Streams (M)", "trend": "Trend"},
        title="Days on chart vs. streams (bubble = viral score)",
    )
    fig.update_layout(**CHART_LAYOUT,
                      title_font=dict(color=TEXT_MAIN, size=14),
                      legend=dict(font=dict(color=TEXT_MUTED)),
                      height=350)
    return fig


# ─── Reusable Style Helpers ───────────────────────────────────────────────────
def card(children, style=None):
    base = dict(background=CARD_BG, borderRadius="10px", padding="16px",
                marginBottom="16px", border=f"1px solid #333")
    if style:
        base.update(style)
    return html.Div(children, style=base)


def metric(label, value, sub=""):
    return html.Div([
        html.P(label, style=dict(fontSize="12px", color=TEXT_MUTED, margin="0 0 4px")),
        html.P(value, style=dict(fontSize="26px", fontWeight="600", color=TEXT_MAIN, margin="0")),
        html.P(sub,   style=dict(fontSize="11px", color=TEXT_MUTED, margin="4px 0 0")),
    ], style=dict(background="#282828", borderRadius="8px", padding="14px", flex="1"))


# ─── Layout ───────────────────────────────────────────────────────────────────
app = Dash(__name__)
app.title = "Spotify Global Trends Dashboard"

app.layout = html.Div(style=dict(background=DARK_BG, minHeight="100vh",
                                  fontFamily="Trebuchet MS, sans-serif", color=TEXT_MAIN,
                                  padding="24px 32px"), children=[

    # Header
    html.Div([
        html.Span("🎵", style=dict(fontSize="28px", marginRight="12px")),
        html.Div([
            html.H1("Spotify Global Trends", style=dict(margin="0", fontSize="28px",
                    fontWeight="700", color=TEXT_MAIN)),
            html.P("Exploratory Data Analysis Dashboard · 178 tracks",
                   style=dict(margin="4px 0 0", fontSize="14px", color=TEXT_MUTED)),
        ])
    ], style=dict(display="flex", alignItems="center", marginBottom="24px",
                  borderBottom=f"1px solid #333", paddingBottom="16px")),

    # Filter bar
    card([
        html.P("Filter by trend:", style=dict(margin="0 12px 0 0", fontSize="13px",
                                               color=TEXT_MUTED, display="inline")),
        dcc.Dropdown(
            id="trend-filter",
            options=[{"label": "All", "value": "All"},
                     {"label": "↑ Rising", "value": "Rising"},
                     {"label": "↓ Falling", "value": "Falling"}],
            value="All",
            clearable=False,
            style=dict(width="180px", display="inline-block", verticalAlign="middle",
                       background="#333", color="#000"),
        ),
        html.Span(" ", style=dict(margin="0 20px")),
        html.P("Filter by longevity:", style=dict(margin="0 12px 0 0", fontSize="13px",
                                                    color=TEXT_MUTED, display="inline")),
        dcc.Dropdown(
            id="longevity-filter",
            options=[{"label": "All", "value": "All"},
                     {"label": "Evergreen", "value": "Evergreen"},
                     {"label": "New", "value": "New"},
                     {"label": "Stable Hit", "value": "Stable Hit"}],
            value="All",
            clearable=False,
            style=dict(width="180px", display="inline-block", verticalAlign="middle"),
        ),
    ], style=dict(background=CARD_BG, borderRadius="10px", padding="14px 16px",
                  marginBottom="16px", border="1px solid #333",
                  display="flex", alignItems="center")),

    # KPI row
    html.Div([
        metric("Total tracks",    "178",    "in dataset"),
        metric("Unique artists",  "99",     "across all genres"),
        metric("Top artist",      "BTS",    "15 tracks in chart"),
        metric("Rising tracks",   "41",     "23% of dataset"),
        metric("Oldest on chart", "3,070",  "days — Perfect, Ed Sheeran"),
    ], style=dict(display="flex", gap="12px", marginBottom="16px")),

    # Row 1: artist bar + genre pie
    html.Div([
        card([dcc.Graph(id="artist-chart", figure=make_artist_chart(), config={"displayModeBar": False})],
             style=dict(flex="1")),
        card([dcc.Graph(id="genre-chart",  figure=make_genre_pie(),    config={"displayModeBar": False})],
             style=dict(flex="1")),
    ], style=dict(display="flex", gap="16px")),

    # Row 2: top tracks (full width)
    card([dcc.Graph(id="tracks-chart", figure=make_top_tracks(), config={"displayModeBar": False})]),

    # Row 3: trend + longevity + country
    html.Div([
        card([dcc.Graph(id="trend-chart",    figure=make_trend_chart(),    config={"displayModeBar": False})],
             style=dict(flex="1")),
        card([dcc.Graph(id="longevity-chart",figure=make_longevity_chart(),config={"displayModeBar": False})],
             style=dict(flex="1")),
        card([dcc.Graph(id="country-chart",  figure=make_country_chart(),  config={"displayModeBar": False})],
             style=dict(flex="1.2")),
    ], style=dict(display="flex", gap="16px")),

    # Row 4: avg streams by genre + scatter
    html.Div([
        card([dcc.Graph(id="genre-streams-chart", figure=make_genre_streams_chart(),
                        config={"displayModeBar": False})], style=dict(flex="1")),
        card([dcc.Graph(id="scatter-chart",        figure=make_days_vs_streams(),
                        config={"displayModeBar": False})], style=dict(flex="1")),
    ], style=dict(display="flex", gap="16px")),

    # Footer insight box
    html.Div([
        html.P("💡 Key Insight", style=dict(fontWeight="600", color=SPOTIFY_GREEN, margin="0 0 6px")),
        html.P("BTS's 15 tracks dominate the top positions with massive fan-driven streams. "
               "Most tracks are 'Falling' — a natural chart cycle. "
               "72% of the dataset is 'Evergreen', showing that timeless music sustains streams "
               "long after its original release. US and UK artists represent 63% of all charting songs.",
               style=dict(fontSize="13px", color=TEXT_MUTED, margin="0", lineHeight="1.6"))
    ], style=dict(background=CARD_BG, border=f"1px solid {SPOTIFY_GREEN}33",
                  borderRadius="10px", padding="16px")),
])


# ─── Callbacks ────────────────────────────────────────────────────────────────
@app.callback(
    Output("tracks-chart", "figure"),
    [Input("trend-filter", "value"),
     Input("longevity-filter", "value")]
)
def update_tracks(trend, longevity):
    filtered = df.copy()
    if trend != "All":
        filtered = filtered[filtered["trend"] == trend]
    if longevity != "All":
        filtered = filtered[filtered["longevity"] == longevity]

    top = filtered.nlargest(15, "streams").copy()
    top["label"] = top["track_name"].str[:28] + " – " + top["artist_name"].str[:15]
    top["streams_M"] = (top["streams"] / 1_000_000).round(2)
    top = top.sort_values("streams")
    colors = [SPOTIFY_GREEN if t == "Rising" else ACCENT_CORAL for t in top["trend"]]

    fig = go.Figure(go.Bar(
        x=top["streams_M"], y=top["label"], orientation="h",
        marker_color=colors,
        text=top["streams_M"].apply(lambda v: f"{v:.1f}M"),
        textposition="outside",
        textfont=dict(color=TEXT_MUTED, size=11),
    ))
    fig.update_layout(**CHART_LAYOUT,
                      title=f"Top 15 tracks · trend={trend} · longevity={longevity}",
                      title_font=dict(color=TEXT_MAIN, size=14),
                      xaxis_title="Streams (millions)",
                      yaxis=dict(gridcolor="#333", zeroline=False),
                      height=520)
    return fig


if __name__ == "__main__":
    print("\n" + "=" * 55)
    print("  🎵 Spotify Dashboard is running!")
    print("  Open your browser at: http://127.0.0.1:8050")
    print("=" * 55 + "\n")
    app.run(debug=True)
