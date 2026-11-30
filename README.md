# Human Impact on Mammal Extinctions

by Alper Fidancı

This is a Streamlit app that looks at which mammals went extinct in the last
130,000 years and whether body size, diet or living on an island made them
more likely to disappear.

## Questions

1. How big were the species that went extinct compared to the ones still alive?
2. Are bigger mammals more likely to go extinct?
3. Does diet matter, or is it mostly size?
4. Which groups lost more species than their size would predict?
## Data

I use `Trait_data.csv` from PHYLACINE 1.2.1 (Faurby et al., 2018). It has body
mass, diet, island status and IUCN status for 5,831 mammal species, including
ones that are already extinct.

The data is not in the repo. The app downloads it into `data/` the first time
it runs. You can also download it with:

```
python -m src.download
```

or get it by hand from https://github.com/MegaPast2Future/PHYLACINE_1.2
(`Data/Traits/Trait_data.csv`) and put it in `data/`.

## How to run

Python 3.12 or newer is required.

```
git clone https://github.com/ekler6464/DSEH-Python-Project---Alper-Fidanc-.git
cd DSEH-Python-Project---Alper-Fidanc-
python -m venv .venv
.venv\Scripts\Activate.ps1      (on Mac/Linux: source .venv/bin/activate)
pip install -r requirements.txt
streamlit run app.py
```

## Files

- `app.py`: the Streamlit app
- `src/download.py`: downloads the data
- `src/loading.py`: loads the data and adds new columns (extinct or not, size class, diet type)
- `src/analysis.py`: the calculations (extinction rates, tables)
- `src/plots.py`: the charts
## Choices I made regarding the dataset

- "Extinct" for the purposes of this analysis corresponds to IUCN status EX, EW (since 1500) or EP (before 1500) in the dataset.
- Body mass is on a log scale because it ranges from a few grams to over 100 tonnes.
- Size classes: under 1 kg, 1-10 kg, 10-45 kg, 45 kg-1 t, over 1 t. 45 kg is
  the usual megafauna cutoff and 1 t is the megaherbivore cutoff in ecology literature.
- A species is a herbivore, carnivore or invertivore if more than 50% of its
  diet is that food. Otherwise it is a generalist.
- Marine mammals are left out by default, but you can add them back in the sidebar.
- Groups with too few species are hidden. You can change the minimum species required in the sidebar.
- For question 4, I give each species the extinction rate of its size class and
  add these up for each group. That is the number of extinctions expected from
  size alone, which I compare with the real number.
## Limitations

- Small extinct species are probably missing because their bones are harder to find.
- The data only says "before 1500" or "after 1500", not exact dates or causes.
- The body mass and diet of extinct species are estimates.
## Sources

1. Smith et al. (2018). Body size downgrading of mammals over the late Quaternary. Science, 360, 310-313.
2. Johnson, C. N. Past and future decline and extinction of species. The Royal Society.
3. Pineda-Munoz, S. & Alroy, J. (2014). Dietary characterization of terrestrial mammals. Proc. R. Soc. B, 281(1789).
4. Martin, P. S. & Wright, H. E. (1967). Pleistocene Extinctions: The Search for a Cause.
5. Owen-Smith, R. N. (1988). Megaherbivores. Cambridge University Press.
6. Faurby, S. et al. (2018). PHYLACINE 1.2: The Phylogenetic Atlas of Mammal Macroecology. Ecology, 99, 2626.
