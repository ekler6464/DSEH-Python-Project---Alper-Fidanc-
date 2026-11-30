"""Draw the charts of the extinction analysis."""

import matplotlib.pyplot as plt
import matplotlib.ticker as mtick
import seaborn as sns

STATUS_ORDER = ["Prehistoric Extinct", "Historically Extinct",
                "Threatened", "Not Threatened"]
MASS_TICKS = [0, 1, 2, 3, 4, 5, 6, 7, 8]
MASS_TICK_LABELS = ["1 g", "10 g", "100 g", "1 kg", "10 kg",
                    "100 kg", "1 t", "10 t", "100 t"]


def plot_rate_bars(rates, title, xlabel):
    """Bar chart of extinction rate per group.

    Parameters
    ----------
    rates : pandas.DataFrame
        Output of extinction_rate(): one row per group, with a "rate" column.
    title : str
        Chart title.
    xlabel : str
        Label of the x-axis (what the groups are).

    Returns
    -------
    matplotlib.figure.Figure
        The finished chart.
    """
    fig, ax = plt.subplots()
    ax.bar(rates.index.astype(str), rates["rate"])
    ax.yaxis.set_major_formatter(mtick.PercentFormatter(1.0))
    ax.set_title(title)
    ax.set_xlabel(xlabel)
    ax.set_ylabel("Share of species extinct")
    return fig


def format_mass(grams):
    """Format a mass in grams as a short readable text.

    Parameters
    ----------
    grams : float
        Mass in grams.

    Returns
    -------
    str
        For example "95 g", "48 kg" or "2.5 t".
    """
    if grams >= 1_000_000:
        return f"{grams / 1_000_000:.1f} t"
    if grams >= 1_000:
        return f"{grams / 1_000:.0f} kg"
    return f"{grams:.0f} g"


def plot_mass_violin(df, title="Body mass of mammals by extinction status"):
    """Violin plot of body mass for each extinction status group.

    Parameters
    ----------
    df : pandas.DataFrame
        Cleaned trait table from clean_traits().
    title : str, optional
        Chart title.

    Returns
    -------
    matplotlib.figure.Figure
        The finished chart.
    """
    fig, ax = plt.subplots(figsize=(9, 5))
    sns.violinplot(data=df, x="status_group", y="log_mass",
                   order=STATUS_ORDER, cut=0, ax=ax)

    counts = df["status_group"].value_counts()
    geo_means = 10 ** df.groupby("status_group")["log_mass"].mean()
    ax.set_xticks(range(len(STATUS_ORDER)))
    ax.set_xticklabels([f"{group}\n(n = {counts[group]})\n"
                        f"geom. mean {format_mass(geo_means[group])}"
                        for group in STATUS_ORDER])
    ax.set_yticks(MASS_TICKS)
    ax.set_yticklabels(MASS_TICK_LABELS)

    ax.set_title(title)
    ax.set_xlabel("")
    ax.set_ylabel("Body mass (log scale)")
    fig.tight_layout()
    return fig


def plot_rate_heatmap(grid, counts, title, xlabel="Diet", ylabel="Body mass"):
    """Heatmap of extinction rates, with the species count in each cell.

    Parameters
    ----------
    grid : pandas.DataFrame
        Output of rate_table(): extinction rates from 0 to 1, with NaN
        for cells with too few species.
    counts : pandas.DataFrame
        Output of count_table() for the same two columns.
    title : str
        Chart title.
    xlabel : str, optional
        Label of the x-axis. Default "Diet".
    ylabel : str, optional
        Label of the y-axis. Default "Body mass".

    Returns
    -------
    matplotlib.figure.Figure
        The finished chart.
    """
    labels = grid.map("{:.0%}".format) + "\nn = " + counts.astype(str)
    fig, ax = plt.subplots()
    sns.heatmap(grid, annot=labels, fmt="", cmap="Blues", ax=ax)
    ax.set_title(title)
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    return fig


def plot_anomaly(anomaly, title, ylabel="Order"):
    """Bar chart of observed minus size-expected extinctions per group.

    Red bars: more extinctions than body size predicts.
    Blue bars: fewer extinctions than body size predicts.

    Parameters
    ----------
    anomaly : pandas.DataFrame
        Output of anomaly_by_group(), with a "difference" column.
    title : str
        Chart title.
    ylabel : str, optional
        Label of the y-axis (what the groups are). Default "Order".

    Returns
    -------
    matplotlib.figure.Figure
        The finished chart.
    """
    data = anomaly.sort_values("difference")
    colors = ["red" if d > 0 else "blue" for d in data["difference"]]

    fig, ax = plt.subplots()
    ax.barh(data.index.astype(str), data["difference"], color=colors)
    ax.axvline(0, color="black")
    ax.set_title(title)
    ax.set_xlabel("Observed minus expected extinctions (number of species)")
    ax.set_ylabel(ylabel)
    fig.tight_layout()
    return fig


def plot_mass_trend(table, title):
    """Scatter plot of extinction rate per body-mass step.

    Parameters
    ----------
    table : pandas.DataFrame
        Output of mass_trend(), with a "rate" column.
    title : str
        Chart title.

    Returns
    -------
    matplotlib.figure.Figure
        The finished chart.
    """

    fig, ax = plt.subplots()
    ax.scatter(table.index, table["rate"])
    ax.set_title(title)
    ax.set_xlabel("Body mass (log scale)")
    ax.set_ylabel("Share of species extinct")
    ax.set_xticks(MASS_TICKS)
    ax.set_xticklabels(MASS_TICK_LABELS)
    return fig


def plot_share_remaining(share,
                         title="The bigger the size class, the more of it was lost"):
    """Line chart of the share of species remaining per size class.

    Parameters
    ----------
    share : pandas.DataFrame
        Output of share_remaining().
    title : str, optional
        Chart title.

    Returns
    -------
    matplotlib.figure.Figure
        The finished chart.
    """
    fig, ax = plt.subplots(figsize=(8.5, 5))
    x = range(len(share))
    for size_class in share.columns:
        ax.plot(x, share[size_class], marker="o", label=size_class)
        last = share[size_class].iloc[-1]
        ax.annotate(f"{last:.0%}", (len(share) - 1, last),
                    xytext=(8, 0), textcoords="offset points", va="center")

    ax.set_xticks(x)
    ax.set_xticklabels(share.index)
    ax.yaxis.set_major_formatter(mtick.PercentFormatter(1.0))
    ax.legend(title="Body mass")
    ax.set_title(title)
    ax.set_ylabel("Species remaining")
    fig.tight_layout()
    return fig
