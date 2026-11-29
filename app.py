"""Streamlit app: Visualizing how humans shaped mammal extinctions."""

import matplotlib.pyplot as plt
import streamlit as st

from src.analysis import (anomaly_by_group, count_table, extinction_rate,
                          fauna_by_period, mass_trend, rate_table,
                          share_remaining)
from src.download import download_traits
from src.loading import clean_traits, land_mammals, load_traits
from src.plots import (plot_anomaly, plot_mass_trend, plot_mass_violin,
                       plot_rate_bars, plot_rate_heatmap,
                       plot_share_remaining)

ANOMALY_GROUPS = {
    "Mammal order": "Order.1.2",
    "Island status": "Island.Endemicity",
    "Diet": "diet_type",
}

HOMININS = {
    "Homo_neanderthalensis": "Neanderthals & Denisovans",
    "Homo_floresiensis": "H. floresiensis",
    "Homo_sapiens": "H. sapiens (us)",
}


@st.cache_data
def get_data():
    """Download the data if needed, then load and clean it (cached).

    Returns
    -------
    pandas.DataFrame
        Cleaned trait table from clean_traits().
    """
    download_traits()
    return clean_traits(load_traits())


def show(fig):
    """Display a matplotlib figure in the app, then close it.

    Parameters
    ----------
    fig : matplotlib.figure.Figure
        The chart to display.
    """
    st.pyplot(fig)
    plt.close(fig)


st.set_page_config(page_title="Human Impact on Mammal Extinctions", layout="centered")
st.title("Human Impact on Mammal Extinctions Since the Last Interglacial Period")
st.write(
    "Over the last ~130,000 years, 353 of 5,831 known mammal species went extinct. "
    "\n\n"
    "During this period, mammals went through an unprecedented wave of extinction "
    "which unusually affected large species more than smaller ones. This phenomenon "
    "of size-based extinction coincides with early human migration patterns and is "
    "largely attributed to the rise of early hominin species [1].\n\n"
    "This analysis aims to measure and visualize which traits have been "
    "correlated with extinction in prehistoric and historic times, "
    "utilizing the dataset PHYLACINE 1.2.1 (Faurby et al., 2018), which contains "
    "the traits of all known mammal species since the last interglacial period."
)

# ---- Load data -------------------------------------------------------------
try:
    all_species = get_data()
except (RuntimeError, FileNotFoundError) as error:
    st.error(f"The data could not be loaded: {error}")
    st.stop()

# ---- Sidebar options -------------------------------------------------------
st.sidebar.header("Options")
land_only = st.sidebar.checkbox("Land mammals only", value=True)
min_species = st.sidebar.slider("Minimum species per group", 5, 50, 10, 5)
show_hominins = st.sidebar.checkbox("Highlight human species", value=True)

df = land_mammals(all_species) if land_only else all_species
st.sidebar.write(f"{len(df)} species, {df['is_extinct'].sum()} extinct")

# ---- Overview --------------------------------------------------------------
st.header("An overview of the data")

col1, col2, col3 = st.columns(3)
col1.metric("Species", len(df))
col2.metric("Extinct", int(df["is_extinct"].sum()))
col3.metric("Megafauna (≥ 45 kg)", int((df["Mass.g"] >= 45_000).sum()))

col1, col2 = st.columns(2)
col1.bar_chart(df["status_group"].value_counts(), horizontal=True)
col2.bar_chart(df["diet_type"].value_counts(), horizontal=True)
st.bar_chart(df["mass_bin"].value_counts(sort=False),
             horizontal=True, sort=False)

fig, ax = plt.subplots()
ax.hist(df["log_mass"], bins=30)
ax.set_xlabel("Body mass (log10 grams)")
ax.set_ylabel("Number of species")
show(fig)

# ---- 1. Who went extinct? --------------------------------------------------
st.header("1. Who went extinct?")
st.write(
    "Throughout the history of the human species, extinction which was specifically caused "
    "by humans came in three waves [2]. The first wave occurred while humans were "
    "still hunter-gatherers, and mainly affected megafauna as human populations migrated "
    "into Eurasia, the Americas, and Oceania. Animals with larger body mass such as mammoths, "
    "ground sloths, and giant kangaroos whose adults previously had little to no natural "
    "predators were particularly vulnerable to these new human settlers who were able to use "
    "projectile weapons and cooperation to hunt even megafauna weighing several tons.\n\n"
    "The second wave was caused by island settlers who caused the extinction of local "
    "megafauna such as giant lemurs through hunting and habitat destruction."
    "\n\nThe third wave began around the year 1500 CE and is currently still ongoing. "
    "It was caused by the rapid growth of the human population paired with increased resource "
    "consumption and globalization. It primarily affected species with smaller mass.\n\n"
    "The violin plot clearly illustrates this information, with the geometric mean being 48 kg "
    "for (land) animals extinct prehistorically and 674 grams for historically extinct animals."
)
highlight = HOMININS if show_hominins else None
show(plot_mass_violin(df, highlight=highlight))

# ---- 2. Size matters -------------------------------------------------------
st.header("2. The bigger the animal, the higher the risk")
show(plot_rate_bars(extinction_rate(df, "mass_bin"),
                    "Extinction rate by body size", "Body mass"))
show(plot_share_remaining(share_remaining(fauna_by_period(df))))
st.caption("Each line starts at 100% of the species in that size class. "
           "The points are not evenly spaced in time, and the last one is "
           "a scenario, not a prediction.")

table, result = mass_trend(df, min_species=min_species)
show(plot_mass_trend(table, result,
                     "Linear trend of extinction rate with body mass"))
st.caption("Each dot is a body-mass step (about x3 in mass); dot size shows "
           "the number of species. The straight line cannot follow the "
           "S-shaped pattern, so it is a rough summary.")

# ---- 3. Size or diet? ------------------------------------------------------
st.header("3. Is it size, or what they ate?")
grid = rate_table(df, "mass_bin", "diet_type", min_species=min_species)
counts = count_table(df, "mass_bin", "diet_type")
show(plot_rate_heatmap(grid, counts, "Extinction rate by body mass and diet"))
st.caption(f"Grey cells: fewer than {min_species} species. Diet type = main "
           "food source if it makes up more than 50% of the diet.")

# ---- 4. Unexpected losses --------------------------------------------------
st.header("4. Who lost more than their size explains?")
choice = st.selectbox("Compare by", list(ANOMALY_GROUPS))
group_col = ANOMALY_GROUPS[choice]
anomaly = anomaly_by_group(df, group_col, min_species=min_species)
show(plot_anomaly(anomaly, f"Observed vs size-expected extinctions by "
                  f"{choice.lower()}", ylabel=""))
with st.expander("Show the table"):
    st.dataframe(anomaly.round(1))

# ---- Sources ---------------------------------------------------------------
st.header("Sources")
st.markdown(
    "1. Smith, F. A., Elliott Smith, R. E., Lyons, S. K., & Payne, J. L. "
    "(2018). Body size downgrading of mammals over the late Quaternary. "
    "*Science*, 360, 310–313. https://doi.org/10.1126/science.aao5987\n"
    "2. Johnson, C. N. *Past and future decline and extinction of "
    "species*. The Royal Society. https://royalsociety.org/news-resources/"
    "projects/biodiversity/decline-and-extinction/\n"
    "3. Martin, P. S. (1967). Prehistoric overkill. In P. S. Martin & "
    "H. E. Wright (Eds.), *Pleistocene Extinctions: The Search for a "
    "Cause*. Yale University Press.\n"
    "4. Owen-Smith, R. N. (1988). *Megaherbivores: The Influence of Very "
    "Large Body Size on Ecology*. Cambridge University Press.\n"
    "5. Pineda-Munoz, S. & Alroy, J. (2014). Dietary characterization of "
    "terrestrial mammals. *Proceedings of the Royal Society B*, 281, "
    "20141173. https://doi.org/10.1098/rspb.2014.1173\n"
    "6. Faurby, S. et al. (2018). PHYLACINE 1.2: The Phylogenetic Atlas of "
    "Mammal Macroecology. *Ecology*, 99, 2626."
)
