# -*- coding: utf-8 -*-
"""
Created on Fri Apr 19 09:09:33 2024

@author: lEO
"""

# Import Libraries
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.colors import Normalize
import seaborn as sns
import joblib
from solution_functions import (eda, extracting_data, 
                                get_data_from_api,
                                set_value_missing_data,
                                count_daily_cases,
                                drop_columns_in_range)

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
indicates for the country Turkmenistan for both confirmedcases and confirmeddeaths, is as good as saying
"NO DATA". Filling with the mean, median, or mode will be a very horrible technique as the dataset would not
be well represented. Neither will a backfill or forwardfill be useful as no data exists. Inserting any value
to replace the missing values will mean we create bias and introduce "lies" about the nature of events that
occured in Turkmenistan.

DATASET -> StringencyIndex
APPROACH -> Drop Row (Comoros and Grenada)
JUSTIFICATION -> Similar situation with what we had with Turkmenistan in the confirmedcases and confirmeddeaths,
Comoros and Grenada, have missing values across all dates for our analysis. Given that all situations hold same
as we explained earlier for the case of Turkmenistan in confirmedcases and confirmeddeaths, it holds valid to 
drop the rows where the country is set to Comoros and Grenada.

DATASET -> StringencyIndex
APPROACH -> Forward Fill or Fillna - 75.0 (Monaco)
JUSTIFICATION -> The missing values in the row for Monaco begin on the 8th of May 2020 till the 10th of May 2020.
What we see 4 days prior to this is that the stringecy index was maintained at a level of 75 out of a 100
in the 4 days before the 8th of May 2020. i.e, stringency index is 75 from 4th of May 2020 till 7th of May 2020.
With this, we can assume the last 3 days from the 8th of May 2020 till the 10th of May 2020 held the same position 
with a stringency index of 75. This can be achieved using a forward fill approach or using fillna and setting the
fill value. This approach can be considered a more resonable approach against other techniques like filling with
the center - mean, median, mode or deciding to drop the rows or columns with the missing values. For our report, 
we settled for using the FILLNA and specifying the value to be 75.0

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
69.440



NOTE: Forward Fill as indicated here is used to describe the filling of values from the previous date to the missing
values. It is seen as a column-wise movement in this dataset and not a row-wise movement as the dates we are considering
are columns not specified in the rows.
Also, we created a function called "set_value_missing_data" that filters the data for Monaco and Mali respectively, fills
the missing values, and returns the dataframe with missing values handled.
"""

# Removing Turkmenistan from confirmedcases and confirmeddeaths
clean_confirmedcases = confirmedcases.dropna()
clean_confirmeddeaths = deathcases.dropna()

# Removing Comoros and Grenada from stringencyindex
clean_stringencyindex = stringencyindex[stringencyindex.iloc[:, 2:].notna().any(axis = 1)]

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

"""





# Q4
# ---> (A) The data given to you in OxCGRT_summary.xlsx reports the total number of
# confirmed cases on daily basis, use this data to calculate the NEW DAILY
# confirmed cases for the period between 20th March and 10th April 2020. 

"""
When calculating the daily cases, we create a function called "count_daily_cases" that counts
the number of daily cases we have per day. After creating this problem and exploring our data,
we run into a problem.
    - NEGATIVE VALUES present accounting for daily cases. This doesn't make any sense as we can
      not have a negative number of new cases a day. This problem is most likely due to data
      entry. 
This problem is properly handled in our function and we use the prior value before the low peak
to represent all occurences of the dip. E.g We see that in Afghanistan on the 19th of March, the 
total confirmed cases is 26. However, on the 20th and 21st of March, the total confirmed cases
is 24 which is less than the 19th. Finally on the 22nd it rises to 34. Our strategy employed when 
calculating the daily cases specifies a rule. The rule states - If the new value is not greater
than the previous value, then the value of the new value is equal to the previous value. Applying
this rule to our example means the total confirmed cases for Afghanistan on the 20th and 21st of
March is set to 26 and the daily cases for those days set to zero.
"""

# Create new dataframe for daily cases
new_daily_confirmedcases = count_daily_cases(clean_confirmedcases) 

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
# STILL SO MUCH TO FIX HERE #############################################
"""
The creation of this heatmap and customization was supported using the following
links and resources:
    1) https://likegeeks.com/seaborn-heatmap-colorbar/
    2) https://seaborn.pydata.org/generated/seaborn.heatmap.html
    3) https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.colorbar.html
    4) https://matplotlib.org/stable/gallery/subplots_axes_and_figures/two_scales.html#sphx-glr-gallery-subplots-axes-and-figures-two-scales-py
"""
plt.figure(figsize = (13, 15))
heatmap = sns.heatmap(data_to_plot.iloc[:, :-1], 
                      cmap = "Oranges", 
                      linewidths = 1, 
                      linecolor = "white",
                      cbar_kws = {"orientation": 'horizontal', 
                                  "pad": 0.1, 
                                  "aspect": 20,
                                  "shrink": 0.75,
                                  "location": "top",
                                  # "ticks": [0, 10000, 20000, 30000],
                                  "drawedges": False,
                                  "label": "New Daily Confirmed Cases"})
heatmap.xaxis.tick_top()
heatmap.set_xlabel('')
heatmap.set_ylabel('')

x_ticks = [0, 7, 14]
x_tick_labels = data_to_plot.columns[x_ticks]

heatmap.set_xticks(x_ticks)
heatmap.set_xticklabels(x_tick_labels, rotation=90)

# Add another y-axis to the right
heatmap_second_axis = heatmap.twinx()
heatmap_second_axis.set_ylabel('')
heatmap_second_axis.set_yticks(range(len(top_10_countries)))
heatmap_second_axis.set_yticklabels(data_to_plot.sort_values("Total")["Total"])

# Adding text to frame - "TOTAL"
plt.text(22.9, 9.6, 
         "Total", 
         rotation = 0, 
         va = "center", 
         ha = "center",
         fontweight = 830,
         fontsize = "xx-large")

plt.tight_layout()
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
"""
wp = {'linewidth': 5, 'alpha':0.8}


plt.figure(figsize = (35, 20))

plt.suptitle("US COVID-19 vs Rest of World", fontsize = 50, fontweight = 550, fontfamily = "serif")
plt.subplot(1, 3, 1)
plt.title("Population", fontsize = 30, fontfamily = "sans-serif", c = "grey")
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
                                        wedgeprops = wp)
# Increase size of texts for population
texts1[0].set_fontsize(20)
texts1[1].set_fontsize(20)

# Increase size of autopct value for population
autotexts1[0].set_fontsize(20)
autotexts1[1].set_fontsize(20)

plt.subplot(1, 3, 2)
plt.title("Confirmed Cases", fontsize = 30, fontfamily = "sans-serif", c = "grey")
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
texts2[0].set_fontsize(20)
texts2[1].set_fontsize(20)

# Increase size of autopct value for confirmed cases
autotexts2[0].set_fontsize(20)
autotexts2[1].set_fontsize(20)

plt.subplot(1, 3, 3)
plt.title("Deaths", fontsize = 30, fontfamily = "sans-serif", c = "grey")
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
texts3[0].set_fontsize(20)
texts3[1].set_fontsize(20)

# Increase size of autopct value for confirmed deaths
autotexts3[0].set_fontsize(20)
autotexts3[1].set_fontsize(20)

plt.tight_layout()
plt.show()





# Q6



