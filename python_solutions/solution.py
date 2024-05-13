# -*- coding: utf-8 -*-
"""
The Data Exploration and Visualization Coursework 1 focuses on testing 3 major
areas of data analysis capabilities:
    1) Data Preparation & Pre-Processing
    2) Data Visualisation – Reproduction & Discussion
    3) Data Interpretation and Analysis

    For this, we provide solutions to 6 questions with steps and justification
for decisions properly explained.
"""

# ADJUST THE COLORS USING THAT SITE SO YOU CAN GET THE PERFECT PIE CHART

# Import Libraries
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib as mpl
from matplotlib.colors import LinearSegmentedColormap
import seaborn as sns
import scipy.stats as ss
import joblib
from solution_functions import (eda, extracting_data,
                                get_data_from_api,
                                set_value_missing_data,
                                count_daily_cases,
                                drop_columns_in_range,
                                categorize_deaths,
                                find_negative_daily_cases)

# PART 1: Data preparation & pre-processing
# Q1
# Get datasets
# text, json, time, encoding, status_code = get_data_from_api(start_year = "2020-01-22", end_year = "2020-05-10")

# Loading the joblib pickle file
json_data = joblib.load("../datasets/Data_OxCGRT")

# Creating a dataframe for the retrieved data
country_code = pd.Series(json_data["countries"], name = "country_code")

# ---> Creating a dataframe for storing data on confirmedcases, confirmeddeaths, stringencyindex
confirmed_data, death_data, stringency_data, stringency_actual_data, stringency_legacy_data, stringency_legacy_disp_data = extracting_data(json = json_data)

# Unpivoting the date columns to allow date time series analysis
unpivot_confirmed_data = pd.melt(frame = confirmed_data, id_vars = "country_code")
unpivot_death_data = pd.melt(frame = death_data, id_vars = "country_code")
unpivot_stringency_data = pd.melt(frame = stringency_data, id_vars = "country_code")

"""
Further analysis only considers confirmed_data, death_data, and stringency_data.
"""

# Create a Pandas Excel writer using ExcelWriter
with pd.ExcelWriter("../datasets/My_OxCGRT_summary.xlsx") as writer:
    # Write each DataFrame to a separate sheet in the Excel file
    try:
        confirmed_data.to_excel(writer, sheet_name = "confirmedcases", index = False)
        death_data.to_excel(writer, sheet_name = "confirmeddeaths", index = False)
        stringency_data.to_excel(writer, sheet_name = "stringencyindex", index = False)
        print("DataFrames saved successfully to My_OxCGRT_summary.xlsx\n\n")
    except FileNotFoundError:
        print("Error: The specified directory or file does not exist.")





# Q2
# Get dataset
confirmedcases = pd.read_excel("../datasets/OxCGRT_summary.xlsx", sheet_name = 0)
deathcases = pd.read_excel("../datasets/OxCGRT_summary.xlsx", sheet_name = 1)
stringencyindex = pd.read_excel("../datasets/OxCGRT_summary.xlsx", sheet_name = 2)

# Unpivoting the date columns to allow date time series analysis
unpivot_confirmedcases = pd.melt(frame = confirmedcases, id_vars = ["country_name", "country_code"])
unpivot_deathcases = pd.melt(frame = deathcases, id_vars = ["country_name", "country_code"])
unpivot_stringencyindex = pd.melt(frame = stringencyindex, id_vars = ["country_name", "country_code"])

# Exploratory data analysis
eda_confirmedcases = eda(confirmedcases)
eda_deathcases = eda(deathcases)
eda_stringencyindex = eda(stringencyindex)

# ---> (A) Identify the missing values in the data of each of the three measures.
# Getting the exact location of nan values in the data
null_confirmedcases = confirmedcases[confirmedcases.isna().any(axis = 1)]
null_confirmeddeaths = deathcases[deathcases.isna().any(axis = 1)]
null_stringencyindex = stringencyindex[stringencyindex.isna().any(axis = 1)]

"""
After successfully extracting the 3 sheets from the OxCGRT_summary.xlsx excel file using pd.read_excel()
and setting the parameter sheet_name to the index of each of the sheets (confirmedcases, confirmeddeaths,
stringencyindex) respectively, we conduct exploratory data analysis (EDA) on the 3 datasetsto find the
total missing values on each sheet.
    - confirmedcases has 110 missing values
    - confirmeddeaths has 110 missing values
    - stringencyindex has 226 missing values

Upon further analysis, we are able to detect the exact location of missing values in our data by combining
the .isna() pandas command and the .any() function to find any location in the confirmedcases, confirmeddeaths, and
and stringencyindex where we have missing values. From this, we find the following:
    - confirmedcases and confimeddeaths:
        The country "Turkmenistan" has no data recorded between values for our analysis. i.e, all data between
        22nd of January 2020 till 10th of May 2020 is missing for Turkmenistan. This accounts for the 110 missing
        values in the confirmedcases and confirmeddeaths datasets.
    - stringencyindex:
        Here, the 216 missing values is made of 3 categories:
            (1) Entire data missing across all dates for a specific country
            (2) Data missing after a certain date till the last date on 10th of May 2020
            (3) Data missing between the dates from 22nd of January 2020 till 10th of May 2020
        From the above category, the countries - Comoros and Grenada, fall into category one
        and accounts for 220 missing values in the stringency index. Monaco falls into category
        two and has data missing from 8th of May 2020 till 10th of May 2020. Finally, Mali has
        data missing between 5th of May 2020 till 7th of May 2020 and falls under the third
        category.
"""

# ---> (B) Choose an appropriate strategy to handle them in each one of the three
# measures. Justify your choice and write the code needed to implement it.

"""
Taking into account our findings in (1A), and treating confirmedcases, confirmeddeaths, and stringency index
as seperate entities we want to perform analysis on, we come up with ways to handle the missing values in each
dataset and provide reasonable justification for our approach.

Given the nature of the missing values in confirmedcases and confirmeddeaths share similarities, we define a
singular approach for solving both cases.

DATASET -> Confirmedcases and Confirmeddeaths
APPROACH -> Drop Row
JUSTIFICATION -> An entire set of missing values between the dates 22nd of January 2020 till 10th of May 2020
is the situation for the country Turkmenistan for both confirmedcases and confirmeddeaths. This is as good as saying
"NO DATA". Filling with the mean, median, or mode will be a very horrible technique as the dataset would not
be well represented. Neither will a backfill or forwardfill be useful as no data exists. Inserting any value
to replace the missing values will mean we create bias and introduce "lies" about the nature of events that
occured in Turkmenistan also taking into account Turkmenistan has a stringency index which peaks at 50.930
on the 25th of March. With this, filling the Turkmenistan row of missing values with ZEROs will be biased as
it doesn't work in accordance with it's respective stringency index. A further preprocessing step consideration
could involve removing Turkmenistan from the stringency index data as well.

DATASET -> StringencyIndex
APPROACH -> Fillna - 0 (Comoros and Grenada)
JUSTIFICATION -> The decision to fill the missing values for the countries Comoros and Grenada, lies in the
following findings:
    1) Cosmos and Grenada appear in the confirmed cases data, confirmed deaths data, and stringency index data.
    Hence, it is a appears to hold some level of insights for analysis.
    2) When we look at the data specific to these countries for their respective confirmed cases and confirmed
    deaths as a way to understand why those missing values exist in their stringency index, we observe something
    very interesting in the data. While these countries had some cases of covid-19, for Comoros, the number of
    recorded confirmed deaths hits a maximum of one person, and for Grenada, there were no deaths recorded.
The findings above lead us to believe that the missing values in the stringency index for Comoros and Grenada
is as a result of the government no establishing any laws or measures to curb down the wide spread of covid-19
in these countries. There is no need to because the number of recorded deaths in these countries was not alarming
at any rate with the maximum combined deaths between these two countries at one person.

DATASET -> StringencyIndex
APPROACH -> Forward Fill or Fillna - 75.0 (Monaco)
JUSTIFICATION -> The missing values in the row for Monaco begin on the 8th of May 2020 till the 10th of May 2020.
What we see 4 days prior to this is that the stringecy index was maintained at a level of 75 out of a 100
in the 4 days before the 8th of May 2020. i.e, stringency index is 75 from 4th of May 2020 till 7th of May 2020.
With this, we can assume the last 3 days from the 8th of May 2020 till the 10th of May 2020 held the same position
with a stringency index of 75. This can be achieved using a forward fill approach or using fillna and setting the
fill value. This approach can be considered a more resonable approach against other techniques like filling with
the center - mean, median, mode or deciding to drop the rows or columns with the missing values. For our report,
we settled for using the FILLNA and specifying the value to be 75.0. Our approach tries to imply that the government
maintained the same levels of law and meaures within these short timeframes.

DATASET -> StringencyIndex
APPROACH -> Forward Fill or Fillna - 69.440 (Mali)
JUSTIFICATION -> It becomes easier to understand our choice for filling the missing values with 69.440 or using a
forward fill which will achieve the same results when we consider the stringency value before the 3 consecutive
missing values is 69.440 and after the missing values is maintained at 69.440. It is safe to assume that the values
within will maintain that same pattern and therefore, we can set the missing values to 69.440. Here, the stringency
index is not a cummulative approach like the confirmedcases and confirmed deaths, so we consider what the data says
prior to the missing values as well. Taking into account the values from the 1st of May 2020 till the 4th of May
2020, we see the stringencyindex for mali set to 69.440. Our missing values occur between 5thof May till the 7th of
May 2020, after which, on the 8th of May 2020 and the 9th of May 2020, we record the same value for stringency index
to be 69.440. Therefore, once again, a valid approach which we have settled for to solve this problem, is to set the
missing values in Mali to 69.440. In our report, we settled for using the FILLNA and specifying the value to be
69.440. Our approach tries to imply that the government maintained the same levels of law and meaures within these
short timeframes.



NOTE: Forward Fill as indicated here is used to describe the filling of values from the previous date to the missing
values. It is seen as a column-wise movement in this dataset and not a row-wise movement as the dates we are considering
are columns not specified in the rows. The forward fill here DOES EXACTLY THE SAME THING AS SPECIFYING THE DESIRED VALUES.
Also, we created a function called "set_value_missing_data" that filters the data for Monaco and Mali respectively, fills
the missing values, and returns the dataframe with missing values handled.
"""

# Removing Turkmenistan from confirmedcases and confirmeddeaths
clean_confirmedcases = confirmedcases.dropna()
clean_confirmeddeaths = deathcases.dropna()

# Filling Comoros with value 0
clean_stringencyindex = set_value_missing_data(data = stringencyindex,
                                               country = "Comoros",
                                               country_column_name = "country_name",
                                               value = 0)

# Filling Grenada with value 0
clean_stringencyindex = set_value_missing_data(data = clean_stringencyindex,
                                               country = "Grenada",
                                               country_column_name = "country_name",
                                               value = 0)

# Filling Monaco with value 75.0
clean_stringencyindex = set_value_missing_data(data = clean_stringencyindex,
                                               country = "Monaco",
                                               country_column_name = "country_name",
                                               value = 75.0)

# Filling Mali with value 69.440
clean_stringencyindex = set_value_missing_data(data = clean_stringencyindex,
                                               country = "Mali",
                                               country_column_name = "country_name",
                                               value = 69.440)

# To destinguish the different EDA
print("\n\n")

# Exploratory Data Analysis after data preprocessing
eda_clean_confirmedcases = eda(clean_confirmedcases)
eda_clean_confirmeddeaths = eda(clean_confirmeddeaths)
eda_clean_stringencyindex = eda(clean_stringencyindex)










# PART 2: Data visualisation – reproduction & discussion
# Q3

"""
To grasp a full understanding of why the linear scale is preferred, we start by
sharing light on what the LINEAR SCALE is against what the LOGARITHIM SCALE does.
Then we look at what the possible impact of these would be for the analysis above
for the Stringency index applied to the Countries (China, South Korea, United States,
France, United Kingdom, Italy) given the Total Number of Confirmed Cases Reported.

Linear Scale:
Linear scaling when used in visualization across the x-axis and y-axis shows the
unit change of values specified by our data. This is used in situation where priority
is placed on seeing the exact value change. A good example towards understanding this
involes moving our data point from 30 units to 45 units and moving 10 units to 25 units.
The resulting linear measurement for this shows a change of 15 units across both
instances and the line generated for this will be exactly the same. A big disadvantage
of the linear scale is range and this is what the Logarithmic scale attempts to rectify.

Logarithmic Scale:
The Logarithmic scale is majorly called upon in visualization when the data we hope
to visualize has a high distinct range of values it encompasses. Unlike the Linear Scale,
the Logarithmic scale handles this properly. This is one way of understanding when the
logarithic scale can be employed. However, what the logarithic scale is more concerned
in visualizing is the PERCENTAGE CHANGES across data points measured (Derek, 2022).
Using the example highlighted above, a movement from 30 units to 45 units and a movement
from 10 units to 25 units is seen as a 50% increase and 150% increase respecitively and
both lines will be plotted in accordance with the percentage changes rather the unit
difference. These changes in the logarithic scale are not considered the same. Another
problem the logarithic scale tries to solve is the insights lost in analysis for smaller
values in a data range that is large. What this means is, in the linear scale, when we
plot values on a graph over a large range, the impact or insights seen from the smaller
values are lost as these changes are over-shadowed by the enoumous changes of the larger
values. In the Logarithmic scale where percentage changes hold paramount, this issue is
nullified.

Impact on our Dataset Analysis and Figure1:
In the graph (Figure 1), we see the logarithmic scale applied to only the x-axis and the
y-axis remains a linear scale. Leaving the y-axis as a linear scale doesn't affect our
analysis as the value range of the stringency index holds for 0 to 100% and this can easily
be represented with our graph. However, the x-axis which analyses the reported number of
covid-19 cases has some very interesting characteristic worth nothing. The value range of
the data for the coutries recorded spans from 0 reported cases to over a million reported
cases in the United States and similar high value changes are also recorded for the other
countries. Choosing the right scale that properly shows these changes, from 0 cases to the
hundreds of thousands, and a million without losing insights, is very paramount and as such,
the Logarithmic scale here proves more beneficial in capturing these changes. The range of
the data is too large to be properly represented by a linear scale for the x-axis while
maintaining the patterns for each countries analysis.

In conclusion, while the linear scale remains a very important measurement scale for data
visualization, it has its limitations which include taking into account changes in small
values when the value range is really large and showing the percentage of values in our
analysis. These are all problems solved by the logarithmic scale. Given the the number of
reported case being plotted on the x-axis spans a large value range from 0 to a maximum of
over a 1,000,000 cases, the decision to use a logarithic scale over the linear scale for
analysis is very much clear, and provides a better solution for interpreting the insights
the analysis was desgnied to discover.
"""





# Q4
# ---> (A) The data given to you in OxCGRT_summary.xlsx reports the total number of
# confirmed cases on daily basis, use this data to calculate the NEW DAILY
# confirmed cases for the period between 20th March and 10th April 2020.

"""
In our initial calculation of the daily confirmed cases, we highlight a possible problem
for our analysis.
    - NEGATIVE VALUES present accounting for daily cases. This doesn't make any sense as we can
      not have a negative number of new cases a day. This problem is most likely due to data
      entry.
This problem was found after performing exploratory data analysis on the daily confirmed cases.
Looking at the descriptive statistics minimum values across each column, we see evidence of these
negative values in our data. Given the nature of our analysis and the source of the data, we make
2 possible assumptions on the reason for these negative cases in our data. The conclusions drawn
from these assumptions define the possible steps which can be taken towards fixing this issue.

1) DATA ENTRY:
    The assumption is made that the decrease in values across the confirmed cases leading to a
    negative daily cases is as a result of errors when computing the values in the data. While
    this assumption can be considered valid, the fact that some of the subsequent values after
    the initial drop in value (down-peak) follow a progressive rise before reaching or getting a
    higher value than the initial value before the down-peak says otherwise.

    APPROACH:
        The function "count_daily_cases" was created to handle this possibility using the parameter
        "method" and setting it to "ffill" which stands for Forward Fill. This implies that for every
        down-peak we observe as we progressively calculate the daily confirmed cases, we replace the
        values of all down-peaks with the value of the total confirmed cases that preceeds it before
        calculating the daily confirmed cases.

2) POSSIBLE MISDIAGNOSIS:
    Another assumption we need to take into account is the possiblity that the down-peaks we observe
    in our confirmed cases data could be as a result of people who were said to have had covid given
    initial diagnosis and symptoms displayed. However, over subsequent days, it was discovered that
    they don't have covid-19.

    APPROACH:
        We set the parameter "method" for the "count_daily_cases" function to "bfill" which stands for
        Backward Fill. This technique finds the down-peak as we move through the confirmed cases when
        calculating the daily confirmed cases. We replace all values of the confirmed cases before the
        down-peak that are greater than the value of the down-peak with the value of the down-peak before
        proceeding to calculate the daily cases.

The possible misdiagnosis assumption looks at the down-peak as the correct values to be specified and
treats all other prior values greater than the down-peak as errors that need to be corrected, while, the
data entry assumption looks at the down-peaks as erros that need to be corrected and uses the immidiate
prior value before the down-peak to replace the value of the down-peak.

For our data, and based off the context of our analysis, we treat all negative values seen in the daily
confirmed cases as instances of POSSIBLE MISDIAGNOSIS and treat the problem with the techniques specified
above.

The countries where the issue of negative values for daily confirmed cases were found include:
    - Afghanistan
    - China
    - Ecuador
    - Spain
    - France
    - Guyana
    - Israel
    - Liberia
    - New Zealand
    - Puerto Rico
    - Portugal
    - Seychelles
    - Uganda
    - Uruguay
    - Zimbabwe
"""

# Initial calculating for the daily cases
daily_confirmedcases_data = clean_confirmedcases.iloc[:, 2:].diff(axis = 1)

# Exploratory Data Analysis for Daily Confirmed Cases
daily_confirmedcases_data_EDA = eda(daily_confirmedcases_data)

# Get the for negative daily cases
negative_daily_confirmedcases = find_negative_daily_cases(clean_confirmedcases)

# Create new dataframe for daily cases
new_daily_confirmedcases = count_daily_cases(clean_confirmedcases, method = "bfill")

# Filter the data for dates within 20th March and 10th April 2020
filtered_data = drop_columns_in_range(data = new_daily_confirmedcases,
                                      start = "20Mar2020",
                                      end = "10Apr2020")
filtered_data = filtered_data.assign(Total = clean_confirmedcases["10Apr2020"].copy())



# ---> (B) Create a heatmap similar to Figure2 based on the derived variable NEW
# DAILY confirmed cases calculated in (a) for the 10 countries that have the
# highest number of confirmed cases on 10th April.

# Filter data to top 10 countries as at 10th of April 2020
top_10_countries = filtered_data.sort_values("Total", ascending = False).reset_index(drop = True)[:10]

# Preparing data for plot
data_to_plot = top_10_countries.set_index("country_name").drop("country_code", axis = 1)


# Visualization
"""
The creation of this heatmap and customization was supported using the following
links and resources:
    1) https://likegeeks.com/seaborn-heatmap-colorbar/
    2) https://seaborn.pydata.org/generated/seaborn.heatmap.html
    3) https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.colorbar.html
    4) https://matplotlib.org/stable/gallery/subplots_axes_and_figures/two_scales.html#sphx-glr-gallery-subplots-axes-and-figures-two-scales-py
    5) https://mdigi.tools/darken-color/#710d0e
    6) http://colrd.com/palette/19079/?download=css
    7) https://matplotlib.org/stable/api/colorbar_api.html
    8) https://seaborn.pydata.org/tutorial/color_palettes.html
    9) https://r02b.github.io/seaborn_palettes/
    10) https://youtu.be/2wRHBodrWuY
    11) https://youtu.be/Eg0NJcUWLRM
    12) https://www.practicalpythonfordatascience.com/ap_seaborn_palette#ylorbr-ylorbr-r
"""

# Get the YlOrRd colormap
cmap = mpl.cm.get_cmap('YlOrRd')

# Define the positions where you want to sample colors (0 to 1)
dark_regions = list(np.linspace(0.8, 1, 50))
middle_regions = list(np.linspace(0.5, 0.8, 10))
lower_regions = list(np.linspace(0.2, 0.5, 5))
least_regions = list(np.linspace(0.05, 0.2, 2))

# Creating a list in the order of teh specified colors
color_regions = [least_regions, lower_regions, middle_regions, dark_regions]
new_cmap = []

# Concatenating the new color scheme
for each_region in color_regions:
    new_cmap += each_region

# Selecting colors from the specified location of new_cmap for cmap
colors = cmap(new_cmap)

# Creating a new colormap from the selected colors
cmap_viz = LinearSegmentedColormap.from_list('custom_cmap', colors)


# ---> FIGURE
# Creating the figure for the plot
plt.figure(figsize = (15, 10))
heatmap = sns.heatmap(data_to_plot.iloc[:, :-1],
                      cmap = cmap_viz,
                      linewidths = 1,
                      linecolor = "white",
                      vmax = 30000,
                      cbar_kws = {"orientation": 'horizontal',
                                  "pad": 0.2,
                                  "aspect": 20,
                                  "shrink": 0.75,
                                  "ticks": [0, 10000, 20000, 30000],
                                  "ticklocation": "top",
                                  "location": "top",
                                  "drawedges": False}
                      )

# ---> CUSTOMIZATIONS
# Getting the colorbar
cbar = heatmap.collections[0].colorbar

# Set the modified labels to the colorbar
cbar.set_ticklabels(["0", "10k", "20k", "30k"])
cbar.ax.tick_params(labelsize = 20, pad = 30, length = 0, labelbottom = True, labeltop = False)
cbar.ax.axvline(x = 0, color = 'darkgray', linewidth = 2)
cbar.ax.axvline(x = 10000, color = 'lightgray', linewidth = 3.5)
cbar.ax.axvline(x = 20000, color = 'lightgray', linewidth = 3.5)
cbar.ax.axvline(x = 30000, color = 'lightgray', linewidth = 3.5)

# Move the xaxis ticks to the top
heatmap.xaxis.tick_top()
# Remove labels from x and y axis
heatmap.set_xlabel('')
heatmap.set_ylabel('')

# Specifying locations for xticks above
x_ticks = [0, 7, 14] # Using the number of distances for each tick in diagram
x_tick_labels = ["03/20", "03/27", "04/03"]

heatmap.set_xticks(x_ticks)
heatmap.set_xticklabels(x_tick_labels, rotation = 0)
heatmap.tick_params(axis = 'y', which = 'major', labelsize = 20, pad = 30, length = 0)
heatmap.tick_params(axis = 'x', which = 'major', labelsize = 20, pad = 15, length = 0)

# Add another y-axis to the right
heatmap_second_axis = heatmap.twinx()
heatmap_second_axis.set_ylabel('')
heatmap_second_axis.set_yticks(range(len(top_10_countries)))
heatmap_second_axis.set_yticklabels(data_to_plot.sort_values("Total")["Total"])
heatmap_second_axis.tick_params(axis = 'both', which = 'major', labelsize = 20, pad = 30)
heatmap_second_axis.tick_params(right = False)

# Remove ticks from x and y axis
heatmap_second_axis.set_yticklabels(heatmap_second_axis.get_yticklabels(), rotation = 0)

# Adding text to frame - "TOTAL"
plt.text(23.9, 9.6,
         "Total",
         rotation = 0,
         va = "center",
         ha = "center",
         fontweight = 830,
         fontsize = "xx-large")

# Adding text to frame - "New Daily confirmed cases"
plt.text(5.3, 12.85,
         "New daily confirmed cases",
          rotation = 0,
          va = "center",
          ha = "center",
          fontweight = 830,
          fontsize = 25)

# Drawing vertical lines indicating the ticks location for 20th of March, 27th of March, and 3rd of April
plt.axvline(x = 0, color = 'darkgray', linestyle = '-', linewidth = 3)
plt.axvline(x = 7, color = 'darkgray', linestyle = '-', linewidth = 3)
plt.axvline(x = 14, color = 'darkgray', linestyle = '-', linewidth = 3)

plt.tight_layout()
plt.savefig("../img/visualizations/heatmap.jpg")
plt.show()





# Q5
# Get data
pie_confirmedcases_restofworld = clean_confirmedcases[["country_name", "10May2020"]].sort_values("10May2020", ascending = False)[1:] # Remove USA before sum
pie_confirmeddeaths_restofworld = clean_confirmeddeaths[["country_name", "10May2020"]].sort_values("10May2020", ascending = False)[1:] # Remove USA before sum

pie_confirmedcases_usa = clean_confirmedcases[["country_name", "10May2020"]].sort_values("10May2020", ascending = False)[:1] # Remove USA before sum
pie_confirmeddeaths_usa = clean_confirmeddeaths[["country_name", "10May2020"]].sort_values("10May2020", ascending = False)[:1] # Remove USA before sum

# ---> Get sums for 10May2020 for confirmed cases and confirmed deaths
sum_values_pie_confirmedcases = pie_confirmedcases_restofworld["10May2020"].sum()
sum_values_pie_confirmeddeaths = pie_confirmeddeaths_restofworld["10May2020"].sum()

# ---> Data to plot pie chart
pie_population = pd.DataFrame({"country_name": ["United States", "Rest of World"],
                               "Population": [328000000, 7800000000]})
data_pie_confirmedcases = pd.DataFrame({"country_name": ["United States", "Rest of World"],
                               "Confirmed Cases": [pie_confirmedcases_usa["10May2020"].values[0], sum_values_pie_confirmedcases]})
data_pie_confirmeddeaths = pd.DataFrame({"country_name": ["United States", "Rest of World"],
                               "Confirmed Deaths": [pie_confirmeddeaths_usa["10May2020"].values[0], sum_values_pie_confirmeddeaths]})


# Visualization of pie chart
"""
References:
    1) https://stackabuse.com/matplotlib-pie-chart-tutorial-and-examples/
    2) https://www.geeksforgeeks.org/plot-a-pie-chart-in-python-using-matplotlib/
    3) https://proclusacademy.com/blog/customize_matplotlib_piechart/
    4) https://stackoverflow.com/questions/52676426/how-to-set-transparency-and-background-colour-for-a-pie-chart-matplotlib
    5) https://matplotlib.org/stable/gallery/pie_and_polar_charts/pie_and_donut_labels.html
    6) https://proclusacademy.com/blog/customize_matplotlib_piechart/#:~:text=Here%E2%80%99s%20how%20you%20can%20do%20it%3A%20Use%20the,pie%20%28%29%20returns%20a%20list%20of%20Text%20instances.
"""
wp = {'linewidth': 5, 'edgecolor': 'white'} # setting parameters for the wedge props
sns.set_palette("muted")

# Creating matplotlib figure
plt.figure(figsize = (35, 20))
plt.suptitle("US COVID-19 vs Rest of World", fontsize = 50, fontweight = 550, fontfamily = "serif")

# Analyzing population dynamics
pie_chart1 = plt.subplot(1, 3, 1)
plt.title("Population", fontsize = 50, fontfamily = "sans-serif", c = "dimgray", pad = 50)
plt.xlabel(f"{pie_population['Population'][0]:,}\n{pie_population['Population'][1]:,}",
           fontsize = 30,
           fontweight = 500,
           color  = "black",
           labelpad = 50)
patches1, texts1, autotexts1 = plt.pie(data = pie_population,
                                        x = "Population",
                                        labels = "country_name",
                                        startangle = 90,
                                        counterclock = False,
                                        autopct = "%1.0f%%",
                                        wedgeprops = wp,
                                        labeldistance = 0.5,
                                        pctdistance = 0.95)

ang = (patches1[0].theta2 - patches1[0].theta1)/2. + patches1[0].theta1
y = np.sin(np.deg2rad(ang))
x = np.cos(np.deg2rad(ang))

# Annotating the pie chart
pie_chart1.annotate("United States\n         4%",
                    xy = (x, y),
                    xytext = (0.5*np.sign(x), 1.25*y),
                    fontsize = 30,
                    horizontalalignment = {-1: "right", 1: "left"}[int(np.sign(x))],
                    arrowprops = dict(arrowstyle = "-",
                                      connectionstyle = "angle,angleA=0,angleB=45"),
                    zorder=0,
                    va="center")

# Increase size of texts for population and removing the label for US
texts1[0].set_fontsize(0)
texts1[1].set_fontsize(30)

# Increase size of autopct value for population and removing the label for US
autotexts1[0].set_fontsize(0)
autotexts1[1].set_fontsize(30)

# Setting the position for the autopct
autotexts1[1].set_position((-0.35, -0.6))  # Example coordinates, adjust as needed



# Analyzing total number of confirmed cases between US and the Rest of World
plt.subplot(1, 3, 2)
plt.title("Confirmed Cases", fontsize = 50, fontfamily = "sans-serif", c = "dimgray")
plt.xlabel(f"{round(data_pie_confirmedcases['Confirmed Cases'][0]):,}\n{round(data_pie_confirmedcases['Confirmed Cases'][1]):,}",
           fontsize = 30,
           fontweight = 500,
           color  = "black",
           labelpad = 50)
patches2, texts2, autotexts2 = plt.pie(data = data_pie_confirmedcases,
                                        x = "Confirmed Cases",
                                        labels = "country_name",
                                        startangle = 90,
                                        counterclock = False,
                                        autopct = '%1.1f%%',
                                        wedgeprops = wp)
# Increase size of texts for confirmed cases
texts2[0].set_fontsize(0)
texts2[1].set_fontsize(0)

# Increase size of autopct value for confirmed cases
autotexts2[0].set_fontsize(35)
autotexts2[1].set_fontsize(0)
autotexts2[0].set_color("white")
autotexts2[0].set_fontweight(550)



# Analyzing total number of confirmed death cases between US and the Rest of World
plt.subplot(1, 3, 3)
plt.title("Deaths", fontsize = 50, fontfamily = "sans-serif", c = "dimgray")
plt.xlabel(f"{round(data_pie_confirmeddeaths['Confirmed Deaths'][0]):,}\n{round(data_pie_confirmeddeaths['Confirmed Deaths'][1]):,}",
           fontsize = 30,
           fontweight = 500,
           color  = "black",
           labelpad = 50)
patches3, texts3, autotexts3 = plt.pie(data = data_pie_confirmeddeaths,
                                        x = "Confirmed Deaths",
                                        labels = "country_name",
                                        startangle = 90,
                                        counterclock = False,
                                        autopct = '%1.1f%%',
                                        wedgeprops = wp)
# Increase size of texts for confirmed deaths
texts3[0].set_fontsize(0)
texts3[1].set_fontsize(0)

# Increase size of autopct value for confirmed deaths
autotexts3[0].set_fontsize(35)
autotexts3[1].set_fontsize(0)
autotexts3[0].set_color("white")
autotexts3[0].set_fontweight(550)

plt.tight_layout()
plt.savefig("../img/visualizations/piechart.jpg")
plt.show()





# Q6
# ---> Getting data for the 4th of May, 2020 for confirmed cases, confirmed deaths, and stringency index
# Confirmed Cases
data_confirmedcases_4thMay2020 = clean_confirmedcases[["country_name", "04May2020"]].set_index("country_name")
# Confirmed Deaths
data_confirmeddeaths_4thMay2020 = clean_confirmeddeaths[["country_name", "04May2020"]].set_index("country_name")
# Stringency Index
data_stringencyindex_4thMay2020 = clean_stringencyindex[["country_name", "04May2020"]].set_index("country_name")


# Data
data_for_viz = data_confirmedcases_4thMay2020.join(data_stringencyindex_4thMay2020,
                                                    how = "left",
                                                    rsuffix = "_StringencyIndex",
                                                    lsuffix = "_ConfirmedCases")

data_for_viz = data_for_viz.join(data_confirmeddeaths_4thMay2020,
                                 how = "left",
                                 rsuffix = "_ConfirmedDeaths")

# Dealing with missing values - Fill values with 0
null_rows = data_for_viz[data_for_viz.isna().any(axis = 1)]
null_count = data_for_viz.isna().sum()
null_total = data_for_viz.isna().sum().sum()
"""
Our analysis of stringencyindex and confirmedcases as at the 4th of May 2020, means we filter the both individual
dataframes (clean_confirmedcases and clean_stringencyindex) to include only the country name and there respective
values on the 4th of May 2020.

For our merge of the two dataframes after filtering, we use a LEFT MERGE. The reason for this is because we are
analyzing confirmed cases and the stringency index attached to it. Given this point for analysis, it is important
to get the stringency index in relation to the confirmed cases. For this, we need a left merge which captures
all possible countries confirmed cases and we then find the stringency index associated with them.

After successfully merging and checking for missing values, we find no missing values in our data.
"""

# ---> Selecting only countries with more than 100 confirmed cases
data_for_viz = data_for_viz[data_for_viz["04May2020_ConfirmedCases"] > 1000]
# ---> Creating a category for the ratio of confirmed cases to death rates for each country
data_for_viz["ConfirmedCases_to_ConfirmedDeaths"] = data_for_viz["04May2020_ConfirmedCases"] / data_for_viz["04May2020"]
# ---> Creating a category for the amount of death rates for each country
data_for_viz["Death Rate"] = data_for_viz["04May2020"].apply(categorize_deaths)
# ---> Renaming columns
data_for_viz.rename(columns = {"04May2020_ConfirmedCases": "Number of Confirmed Cases",
                               "04May2020_StringencyIndex": "Government Stringency Index",
                               "04May2020": "Number of Death Cases"}, inplace = True)

# Computing Pearson r correlation coefficient
correlation_coefficient, p_value = ss.pearsonr(x = data_for_viz["Number of Confirmed Cases"],
                                               y = data_for_viz["Government Stringency Index"])

# Visualization
"""
References:
    1) https://www.geeksforgeeks.org/how-to-plot-logarithmic-axes-in-matplotlib/
    2) https://www.geeksforgeeks.org/seaborn-bubble-plot/
    3) https://seaborn.pydata.org/generated/seaborn.scatterplot.html
    4) https://stackoverflow.com/questions/62163460/remove-a-legend-section-from-a-seaborn-plot
"""
# Creating the frame
plt.figure(figsize = (20, 15))
# Setting the color scheme
sns.set_palette("tab10")
# Creating the scatter plot
scatter_plot = sns.scatterplot(data = data_for_viz,
                x = "Number of Confirmed Cases",
                y = "Government Stringency Index",
                size = "Number of Death Cases",
                sizes = (50, 50000),
                alpha = 0.6,
                hue = "Death Rate")
# Adding text for correlation coefficient and p-value
plt.text(s = f"Pearson Correlation Coefficient: {round(correlation_coefficient, 2)}\nP-value: {round(p_value, 2)}",
         x = 900, y = 30,
         fontweight = 650,
         fontsize = 15)

# ---> Adding text for identifying the countries with High and Extremely-High death rates
data_high_death_rates = data_for_viz.sort_values("Number of Death Cases", ascending = False)
data_high_death_rates = data_high_death_rates[(data_high_death_rates["Death Rate"] == "High") | (data_high_death_rates["Death Rate"] == "Extremely-High")].reset_index()
data_high_death_rates = data_high_death_rates[["country_name", "Number of Confirmed Cases", "Government Stringency Index"]]
# ---> Preparing data
name_country = data_high_death_rates.country_name.values
data_high_death_rates = data_high_death_rates.drop("country_name", axis = 1).values
# ---> Adding text
for country, x_value, y_value in zip(name_country, data_high_death_rates[:, 0], data_high_death_rates[:, 1]):
    if country == "United Kingdom":
        country = "UK"
    if country != "United States":
        plt.text(x = x_value + 100000, y = y_value - 0.60, s = country, fontweight = 550, fontsize = "large")
    else:
        country = "USA"
        plt.text(x = x_value - 700000, y = y_value - 10.90, s = country, fontweight = 550, fontsize = 35)

# ---> Adding text for identifying the top 5 countries with lowest confirmed cases to confirmed deaths ratio
data_confirmedcases_death_rates = data_for_viz.sort_values("ConfirmedCases_to_ConfirmedDeaths", ascending = True)
data_confirmedcases_death_rates = data_confirmedcases_death_rates.head().reset_index()
data_confirmedcases_death_rates = data_confirmedcases_death_rates[["country_name", "Number of Confirmed Cases", "Government Stringency Index"]]
# ---> Preparing data
name_country1 = data_confirmedcases_death_rates.country_name.values
data_confirmedcases_death_rates = data_confirmedcases_death_rates.drop("country_name", axis = 1).values
# ---> Adding text
for country, x_value, y_value in zip(name_country1, data_confirmedcases_death_rates[:, 0], data_confirmedcases_death_rates[:, 1]):
    if country not in ["United States", "Italy", "United Kingdom", "Spain", "France"]: # Countries we have already labelled prior as countries with the most confirmed deaths
        plt.text(x = x_value + 15000, y = y_value - 0.35, s = country, fontweight = 850, fontsize = "medium", color = "grey")

# extract the existing handles and labels
h, l = scatter_plot.get_legend_handles_labels()

# Creating a logarithmic scale for the x-axis
plt.xscale("log")
plt.title("Analyzing the Relationship Between Confirmed Cases and Stringency Index",
          fontweight = 730, fontsize = 20, pad = 20)
plt.grid(alpha = 0.3)
plt.xlabel("Logarithmic Scale for Confirmed Cases", fontsize = 20, labelpad = 20)
plt.ylabel("Stringency Index", fontsize = 20, labelpad = 20)
plt.legend(h[0:7], l[0:7], loc=4, fontsize=13)
plt.savefig("../img/visualizations/bubblechart.jpg")
plt.show()

"""
The correlation coefficient achieved between the total number of confirmed cases and the government stringency index is
-0.07 indicating no correlation between the two variables. Our findings are not statistically significant as we obtain
a p-value above the 0.05 confidence-interval. With a p-value of 0.54, we cannot reject the null hypothesis at a
significance level of 0.05. This means that the observed correlation coefficient is not statistically significant, and
we do not have sufficient evidence to conclude that the observed correlation is not due to random chance.

From our graph, we are able to focus our conversation on countries who have high and extremely-high death rates. The
countries who fall into this category are:
    - United States of America (Extremely-High)
    - France (High)
    - Spain (High)
    - United Kingdom (High)
    - Italy (High)

The countries who are categorized by high death rates are colored purple as seen in our graph. While the United States of
America which is the only country falling into the category of extremly-high death rates with over 72,365 confirmed deaths
is colored brown in our graph.

Focusing on the earlier mentioned countries, we learn the following:
    1) United States of America (USA) - Confirmed Cases (1185709) - Stringency Index (72.69) - Number of Death Cases (72365)
    2) Spain - Confirmed Cases (218011) - Stringency Index (81.940) - Number of Death Cases (25428)
    3) Italy - Confirmed Cases (211938) - Stringency Index (75) - Number of Death Cases (29079)
    4) United Kingdom (UK)- Confirmed Cases (191843) - Stringency Index (79.63) - Number of Death Cases (28490)
    5) France - Confirmed Cases (169405) - Stringency Index (87.96) - Number of Death Cases (25168)


For our analysis, we introduce some new variables to help draw insights from our graph. These new variables are:
    1) Death Rate
    2) Confirmed Cases to Confirmed Deaths Ratio

DEATH RATE:
The death rate tells us the degree to which we classify the amounts of confirmed deaths registered between the
following categories:
    Low - Moderately Low - Average - Moderately High - High - Extremely High
For this, we define an index:
    if number of confirmed deaths < 100 -> Low
    if number of confirmed deaths < 1000 -> Moderate-Low
    if number of confirmed deaths < 5000 -> Average
    if number of confirmed deaths < 10000 -> Moderate-High
    if number of confirmed deaths < 50000 -> High
    if number of confirmed deaths > 50000 -> Extremely-High
It was through this index, we were able to filter our data to annotate points where death rate are either high
or extremely high. Here, USA, Spain, Italy, UK, and France were highlighted and colored black.

CONFIRMED CASE TO CONFIRMED DEATH RATIO:
This is calculated by dividing the total number of confirmed cases by the total number of deaths. The returned value
tells us how many cases we expect to see in a specific country before we record our first death. This value when low
indicates high deaths in relation to confirmed cases and high values indicate low number of registered deaths in relation
to the confirmed cases. This measure serves a better way to evaluate the true level of deaths across all countries involved.
For our analysis, we focus on the top 5 countries with the lowest Confirmed Cases to Confirmed Deaths Ratio. Here, Belgium,
France, UK, Italy, and Peru record the lowest values respectively. Theses countries are highlighted by a gray color in our graph
however, France, UK, Italy, had previously been highlighted amongst the countries with the most death rates, hence, they maintain
their initial annotation color of black and only Peru and Belgium get added to the annotations with a grey color.

In conclusion, we learn from our analysis of the data and the graph that the countries with the most death rates are the
countries with the most confirmed cases. This led us to attempt finding a better measure that focuses on the true impact of covid-19
on the respective contries by considering the ratio of their confirmed cases to confirmed deaths. From this, we learn that Belgium
was most affected by Covid-19 as on 4th of May, recording the least confirmed cases to confirmed deaths ratio. This proves a better
view on the impact than considering just the most death rates where we see the USA rank first.
"""
