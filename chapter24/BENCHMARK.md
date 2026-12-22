# The 2005 scores against the public record

## The question

Did the order given by the 2005 scores match the order in which the technologies were later put to use?

## The scores

The Galvin Electricity Initiative held a workshop in Chicago on September 28 and 29, 2005. The report, *Technology Scanning, Mapping, and Foresight* (Galvin Electricity Initiative 2006), combined its results with an earlier task into a matrix of seventeen elements (Table 3-2) and assigned each to a region of the interaction plot (Table 3-3). The regions run from foundations, which support the others, through feeders, synergy, and applications to pre-production. The report looked 10 to 20 years ahead. It gave no dates for single elements.

## The method

1. For each element, find one public national measure for the United States that can be written as a share of a whole.
2. Mark how well the measure fits the element: direct, partial, or indirect.
3. Take the latest share. Compare every pair of elements from two different regions. A pair agrees with the report when the element from the earlier region has the larger share.
4. Count how many of all possible assignments of the same regions to the same elements would agree at least as well.

`benchmark.py` does steps 3 and 4 from `data/benchmark_2005_scores_against_record.csv`, which lists every figure with its source.

## The result

| Set | Pairs that agree | Pairs against | Chance of doing as well at random |
|---|---|---|---|
| All ten measured elements | 27 | 5 | about 1 in 70 |
| Without computers and home broadband | 13 | 5 | about 1 in 7 |

All five pairs against come from one element, efficient appliances, measured here by LED lighting. It went from 4 percent of households in 2015 to 63 percent in 2024 and passed every feeder. Its utilization score in 2006 was 29, among the lowest in the matrix, so the scores themselves show it needed little from the other elements. That was noticed after the fact and is not a test.

## The limits

- The measures were chosen in December 2026, with the outcomes known. Another person could choose others. A fair test fixes the measures before looking.
- Two foundations were already common when they were scored: 62 percent of households had a computer in 2003, and in December 2005 between 23 and 41 percent of adults had broadband at home, depending on where they lived. For them the present share says as much about 2005 as about the years since.
- The shares are of different wholes: meters, households, customers, generation, capacity. Comparing them gives a rough order only.
- Most measures cover part of the element. An advanced meter is one kind of sensor. Net metering is one kind of grid interface. Wind and solar stand in for power electronics because most of them connect through converters.
- The figure for control hierarchy is an estimate by the Department of Energy for one function, and the source does not say what it is a share of.
- State and federal policy drove much of the deployment. The technology scores do not contain policy as a cause.
- It is one workshop, in one country. It is one application of the method among many, used here because its scores are public and old enough to check.

## Elements not checked

| Element | Group in the report | Reason |
|---|---|---|
| DC systems | Feeder | No national count found |
| Electrotechnologies | Synergy | Covers a wide group of end uses; no single measure found |
| Increased power flow | Synergy | No share found. The Department of Energy reported in April 2024 that wide adoption of advanced conductors and several grid-enhancing technologies was lagging |
| Power quality technologies | Application | No national measure found |
| Hardened appliances | Pre-production | No national measure found |
| Environmentally friendly devices | Pre-production | Too broad in the report for one measure |
| Safety products | Pre-production | Too broad in the report for one measure |

Six of these seven are in the later groups, where the least deployment would be expected. Their absence could hide cases that agree or cases that do not.

If you know a better measure for any element, open an issue with its source.

## Sources

- Galvin Electricity Initiative, *Technology Scanning, Mapping, and Foresight*, principal investigators M. Amin and L. Carlson, EPRI, Palo Alto, CA, and The Galvin Project, Inc., Chicago, IL, 2006. https://massoud-amin.umn.edu/sites/massoud-amin.umn.edu/files/2020-03/galvin_initiative_task3.pdf
- Federal Energy Regulatory Commission, *2008 Assessment of Demand Response and Advanced Metering*, December 2008.
- U.S. Energy Information Administration, *Electric Power Annual*, Tables 4.10 and 10.5; *Today in Energy*, May 15, 2012; September 5, 2024 (https://www.eia.gov/todayinenergy/detail.php?id=63025); March 12, 2025 (https://www.eia.gov/todayinenergy/detail.php?id=64705); March 20 and March 23, 2026; and the 2026 article on small-scale solar generation, https://www.eia.gov/todayinenergy/detail.php?id=68324
- U.S. Census Bureau, *Computer and Internet Use in the United States: 2003* (P23-208) and *2021* (ACS-56).
- Pew Research Center, "Home broadband use by community type," October 19, 2026, https://www.pewresearch.org/chart/home-broadband-use-by-community-type/
- U.S. Department of Energy, *Pathways to Commercial Liftoff: Innovative Grid Deployment*, April 2024, Table 5, https://www.energy.gov/sites/default/files/2025-07/LIFTOFF_DOE_Innovative-Grid-Deployment.pdf
- Center for Climate and Energy Solutions, "Microgrids."
