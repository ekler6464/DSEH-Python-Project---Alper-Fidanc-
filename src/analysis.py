"""Compute characteristics of extinct species from the cleaned trait table."""

import numpy as np
import pandas as pd

THREATENED_CODES = ["CR", "EN", "VU"]


def anomaly_by_group(df, group_col="Order.1.2", min_species=20):
    """Compare observed and size-expected extinctions per group.

    Each species gets the extinction rate of its mass bin as its
    expected probability of extinction. Summing these per group gives
    the number of extinctions expected from body size alone, and the
    difference to the observed number is the anomaly.

    The default value for group_col is by "Order.1.2", but it can
    be modified to any other column from the trait data file in order to
    run an analysis showing expected versus actual extinction rates
    for the specific traits in question.

    Parameters
    ----------
    df : pandas.DataFrame
        Cleaned trait table from clean_traits().
    group_col : str, optional
        Column to group by. Default "Order.1.2".
    min_species : int, optional
        Groups with fewer species are left out. Default 20.

    Returns
    -------
    pandas.DataFrame
        One row per group with n_species, observed, expected and
        difference (observed - expected), sorted by difference.
    """
    expected_prob = df.groupby("mass_bin", observed=True)[
        "is_extinct"].transform("mean")

    result = df.assign(expected=expected_prob).groupby(group_col).agg(
        n_species=("is_extinct", "size"),
        observed=("is_extinct", "sum"),
        expected=("expected", "sum"),
    )
    result["difference"] = result["observed"] - result["expected"]
    result = result[result["n_species"] >= min_species]
    return result.sort_values("difference", ascending=False)


def mass_trend(df, step=0.5, min_species=10):
    """Extinction rate for narrow steps of log10 body mass.

    Parameters
    ----------
    df : pandas.DataFrame
        Cleaned trait table from clean_traits().
    step : float, optional
        Width of each log-mass step. Default 0.5 (about x3 in mass).
    min_species : int, optional
        Steps with fewer species are left out. Default 10.

    Returns
    -------
    pandas.DataFrame
        One row per log-mass step, with n_species and rate.
    """
    steps = np.floor(df["log_mass"] / step) * step
    table = df.groupby(steps)["is_extinct"].agg(n_species="size",
                                                rate="mean")
    return table[table["n_species"] >= min_species]


def count_table(df, row_col, col_col):
    """Number of species for every combination of two columns.

    Parameters
    ----------
    df : pandas.DataFrame
        Cleaned trait table from clean_traits().
    row_col : str
        Column whose values become the rows, e.g. "mass_bin".
    col_col : str
        Column whose values become the columns, e.g. "diet_type".

    Returns
    -------
    pandas.DataFrame
        Grid of species counts, with 0 for empty combinations.
    """
    return df.pivot_table(index=row_col, columns=col_col,
                          values="is_extinct", aggfunc="size",
                          observed=True, fill_value=0)


def fauna_by_period(df):
    """Stack the species alive at four points in time into one table.

    First period: all species known from the last ~130,000 years. 1500 CE:
    without species extinct before 1500 (EP). Today: without any extinct
    species. Future: a scenario in which today's threatened species
    (CR, EN, VU) are lost.

    Parameters
    ----------
    df : pandas.DataFrame
        Cleaned trait table from clean_traits().

    Returns
    -------
    pandas.DataFrame
        The selected species for each period, one below the other, with
        an extra "period" column naming the point in time.
    """
    status = df["IUCN.Status.1.2"]
    alive_today = ~df["is_extinct"]
    periods = {
        "All species\n(since ~130,000 years ago)": df,
        "1500 CE": df[status != "EP"],
        "Today": df[alive_today],
        "Future?\n(threatened lost)":
            df[alive_today & ~status.isin(THREATENED_CODES)],
    }
    parts = [species.assign(period=name) for name, species in periods.items()]
    return pd.concat(parts, ignore_index=True)


def share_remaining(df):
    """Share of each size class still present at four points in time.

    First period: all species known from the last ~130,000 years. 1500 CE:
    without species extinct before 1500. Today: without any extinct
    species. Future: a scenario in which today's threatened species
    are lost.

    "First period" is all known mammals from the last 130_000 years.
    "1500 CE" excludes species which were extinct prehistorically.
    "Today" excludes all extinct species.
    "Future": hypothetical scenario which excludes threatened species from "Today".

    Parameters
    ----------
    df : pandas.DataFrame
        Cleaned trait table from clean_traits().

    Returns
    -------
    pandas.DataFrame
        One row per period, one column per mass bin. Values are the
        number of species relative to the first period (1.0 = 100%).
    """
    alive = ["Threatened", "Not Threatened", "Data Deficient"]
    safe = ["Not Threatened", "Data Deficient"]

    all_species = df["mass_bin"].value_counts(sort=False)
    in_1500 = df[df["status_group"] != "Prehistoric Extinct"]["mass_bin"].value_counts(sort=False)
    today = df[df["status_group"].isin(alive)]["mass_bin"].value_counts(sort=False)
    future = df[df["status_group"].isin(safe)]["mass_bin"].value_counts(sort=False)

    counts = pd.DataFrame([all_species, in_1500, today, future],
                          index=["All species\n(since ~130,000 years ago)",
                                 "1500 CE", "Today",
                                 "Future?\n(threatened lost)"])
    return counts / all_species


def rate_table(df, row_col, col_col, min_species=10):
    """Extinction rate for every combination of two columns.

    Cells with fewer than min_species species are set to NaN,
    because rates based on very few species are not meaningful.

    Parameters
    ----------
    df : pandas.DataFrame
        Cleaned trait table from clean_traits().
    row_col : str
        Column whose values become the rows, e.g. "mass_bin".
    col_col : str
        Column whose values become the columns, e.g. "diet_type".
    min_species : int, optional
        Minimum number of species for a cell to be shown. Default 10.

    Returns
    -------
    pandas.DataFrame
        Grid of extinction rates (0 to 1), with NaN for small cells.
    """
    rates = df.pivot_table(index=row_col, columns=col_col,
                           values="is_extinct", aggfunc="mean",
                           observed=True)
    return rates.where(count_table(df, row_col, col_col) >= min_species)