"""Streamlit app: Visualizing how humans shaped mammal extinctions."""

import matplotlib.pyplot as plt
import streamlit as st

from src.analysis import (anomaly_by_group, count_table, geo_mean_mass,
                          mass_trend, rate_table, share_remaining)
from src.download import download_traits
from src.loading import clean_traits, land_mammals, load_traits
from src.plots import (MASS_TICK_LABELS, MASS_TICKS, format_mass,
                       plot_anomaly, plot_mass_trend, plot_mass_violin,
                       plot_rate_heatmap, plot_share_remaining)

ANOMALY_GROUPS = {
    "Mammal order": "Order.1.2",
    "Island status": "Island.Endemicity",
    "Diet": "diet_type",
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

hist_fig, hist_ax = plt.subplots()
hist_ax.hist(df["log_mass"], bins=30)
hist_ax.set_xticks(MASS_TICKS)
hist_ax.set_xticklabels(MASS_TICK_LABELS)
hist_ax.set_xlabel("Body mass (log scale)")
hist_ax.set_ylabel("Number of species")
show(hist_fig)

# ---- 1. Who went extinct? --------------------------------------------------
geo_means = geo_mean_mass(df)
st.header("1. Who went extinct?")
st.write(
    "Throughout the history of the human species, extinction which was specifically caused "
    "by us came in three waves [2]. The first wave occurred while humans were "
    "still hunter-gatherers, and mainly affected megafauna as human populations migrated "
    "into Eurasia, the Americas, and Australia. Animals with larger body mass such as mammoths, "
    "ground sloths, and giant kangaroos whose adults previously had little to no natural "
    "predators were particularly vulnerable to these new human settlers who were able to use "
    "projectile weapons and cooperation to hunt even megafauna weighing several tons.\n\n"
    "The second wave was caused by island settlers who caused the extinction of local "
    "megafauna such as giant lemurs through hunting and habitat destruction.\n\n"
    "Taking this information into account, marine mammals have been excluded from the plots "
    "by default, but can be included by unselecting the (Land mammals only) sidebar option."
    "\n\nThe third wave began around the year 1500 CE and is currently still ongoing. "
    "It was caused by the rapid growth of the human population paired with increased resource "
    "consumption and globalization. It primarily affected species with smaller mass. This third "
    "wave of extinction is classified as Historically Extinct in the PHYLACINE dataset.\n\n"
    "The violin plot below clearly illustrates this, with the geometric mean being "
    f"{format_mass(geo_means['Prehistoric Extinct'])} for animals extinct prehistorically and "
    f"{format_mass(geo_means['Historically Extinct'])} for historically extinct animals."
)
show(plot_mass_violin(df, geo_means))

# ---- 2. Size matters -------------------------------------------------------
st.header("2. Does extinction risk increase with mass?")

st.write("The scatter plot below shows the share of extinct species belonging to each "
         "log-mass step. The log scale was used for most plots because it results in a "
         "more normal distribution compared to the regular mass values which would be "
         "heavily right-skewed, making the plots unreadable."
)

step = st.slider("", 0.1, 1.0, 0.5, 0.1)
st.caption("Width of each body-mass step (log10). "
           f"Each dot is a body-mass step of about x{10 ** step:.1f} in mass.")
table = mass_trend(df, step=step, min_species=min_species)
show(plot_mass_trend(table, "Extinction rate by body mass"))

st.write("The plot below visualizes the percentage of species lost throughout time, "
         "with each line representing a different weight bin. The final time period "
         "is a hypothetical scenario where all currently threatened species became extinct. "
         "It must be taken into consideration that the lines are not evenly spaced in time."
)
show(plot_share_remaining(share_remaining(df),
                          "Species with larger mass became extinct more often"))

# ---- 3. Size or diet? ------------------------------------------------------
st.header("3. Is extinction related to size, or diet?")
st.write("One might expect that animals who competed with early humans for the same resources "
         "became extinct more often than ones whose diets differed from humans'. The heatmap "
         "given below suggests otherwise, showing that the extinction rates for carnivores "
         "and herbivores are similar when their mass is accounted for. Therefore, it "
         "can be argued that herbivores lost more species because they had more members who "
         "were larger, not because of their diet.\n\n"
         "However, there must be a sufficient number of species per weight group for such "
         "an analysis to have meaningful results. This is why the heatmap cells have to exceed "
         "a minimum number of species to show up on the plot. This number can be adjusted using "
         "the slider on the sidebar, hiding the cells with an insufficient number of species."
)
grid = rate_table(df, "mass_bin", "diet_type", min_species=min_species)
counts = count_table(df, "mass_bin", "diet_type")
show(plot_rate_heatmap(grid, counts, "Extinction rate by body mass and diet"))
st.caption(f"Blank cells: fewer than {min_species} species. Diet type = "
           "main food source if it makes up more than 50% of the diet [3].")

# ---- 4. Unexpected losses --------------------------------------------------
st.header("4. Who lost more than their size explains?")
st.write("Unlike previous analyses, the aim of this plot is to see which groups of "
         "species became extinct more or less than their size would predict. Each species "
         "is attributed with the expected extinction rate of its mass bin; and adding these "
         "up per group gives the number of expected extinctions per group. Bars show observed "
         " divided by expected extinctions on a log scale. Ratios can be misleading for groups "
         "with small numbers of species, so the minimum species per group slider is useful. "
         "It is possible to compare by mammal order, island status, and diet. \n\n"
         "Results show that species living on isolated islands went extinct much more often "
         "than the baseline of their mass bins, while species living on mainland went extinct "
         "less than expected. This is consistent with the second wave of extinction mentioned "
         "earlier in the analysis where human settlers hunted island megafauna to extinction. "
         "Additionally, results once again highlight the extinction rate similarity between "
         "carnivores and herbivores. \n\n"
         "For n=25, the group with the biggest unexpected extinction ratio is Diprotodontia, which "
         "include species of kangaroos, koalas, wombats, and possums (Australia's lost megafauna). "
)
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
    "3. Pineda-Munoz, S. & Alroy, J. (2014). Dietary characterization of "
    "terrestrial mammals. *Proceedings of the Royal Society B*, 281(1789), "
    "20141173. https://doi.org/10.1098/rspb.2014.1173\n"
    "4. Martin, P. S. (1967). Prehistoric overkill. In P. S. Martin & "
    "H. E. Wright (Eds.), *Pleistocene Extinctions: The Search for a "
    "Cause*. Yale University Press.\n"
    "5. Owen-Smith, R. N. (1988). *Megaherbivores: The Influence of Very "
    "Large Body Size on Ecology*. Cambridge University Press.\n"
    "6. Faurby, S. et al. (2018). PHYLACINE 1.2: The Phylogenetic Atlas of "
    "Mammal Macroecology. *Ecology*, 99, 2626."
)
