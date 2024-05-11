# -*- coding: utf-8 -*-
"""
Functions utilised towards scraping, exploring, understanding, and analysing the
OxCGRT dataset.
"""

# Import Libraries
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import requests
import joblib

# Defining Functions
def eda(dataset: pd.DataFrame, 
        bin_size: int or list = None, 
        graphs: bool = False,
        only_graphs: bool = False,
        hist_figsize: tuple = (15, 10),
        corr_heatmap_figsize: tuple = (15, 10),
        pairplot_figsize: tuple = (15, 10),
        get_nan: str = "any") -> dict:
    
    if only_graphs != True:
        data_unique = {}
        data_category_count = {}
        data_numeric_count = {}
        dataset.info()
        data_head = dataset.head()
        data_tail = dataset.tail()
        data_mode = dataset.mode().iloc[0]
        data_descriptive_stats = dataset.describe()
        data_more_descriptive_stats = dataset.describe(include = "all", 
                                                       datetime_is_numeric=True)
        data_correlation_matrix = dataset.corr(numeric_only = True)
        data_distinct_count = dataset.nunique()
        data_count_duplicates = dataset.duplicated().sum()
        data_count_null = dataset.isnull().sum()
        data_total_null = dataset.isnull().sum().sum()
        for each_column in dataset.columns: # Loop through each column and get the unique values
            data_unique[each_column] = dataset[each_column].unique()
        for each_column in dataset.select_dtypes(object).columns: 
            # Loop through the categorical columns and count how many values are in each category
            data_category_count[each_column] = dataset[each_column].value_counts()
        for each_column in dataset.select_dtypes(exclude = object).columns: 
            # Loop through the numeric columns and count how many values are in each category
            data_numeric_count[each_column] = dataset[each_column].value_counts()
        
        if get_nan == "all":
            nan_data = dataset[dataset.isna().all(axis = 1)]
        elif get_nan == "any":
            nan_data = dataset[dataset.isna().any(axis = 1)]
        
    if graphs == True:
        # Visualising Histograms
        dataset.hist(figsize = hist_figsize, bins = bin_size)
        plt.show()
        
        if only_graphs != False:
            # Creating a heatmap for the correlation matrix
            plt.figure(figsize = corr_heatmap_figsize)
            sns.heatmap(data_correlation_matrix, annot = True, cmap = 'coolwarm')
            plt.show()
        
        # Creating the pairplot for the dataset
        plt.figure(figsize = pairplot_figsize)
        sns.pairplot(dataset) # Graph of correlation across each numerical feature
        plt.show()
    
    if only_graphs != True:
        result = {"data_head": data_head,
                  "data_tail": data_tail,
                  "data_mode": data_mode,
                  "data_descriptive_stats": data_descriptive_stats,
                  "data_more_descriptive_stats": data_more_descriptive_stats,
                  "data_correlation_matrix": data_correlation_matrix,
                  "data_distinct_count": data_distinct_count,
                  "data_count_duplicates": data_count_duplicates,
                  "data_count_null": data_count_null,
                  "data_total_null": data_total_null,
                  "data_unique": data_unique,
                  "data_category_count": data_category_count,
                  "data_numeric_count": data_numeric_count,
                  "data_nan": nan_data,
                  }
        return result
    
    
def extracting_data(json) -> list:
    """
    The dictionaries below store the dataframe consisting of eachdays statistic for the following
    defined objects.
    
    In recreating the datasets for confirmedcases, deaths, and stringency, the following issues
    where considered:
        1) A scenario where on a specified day, the country code is different
        2) A scenario where a country on a specific day has no deaths, confirmedcases,
        or any of the stringency data specified.
        
    Taking these problems into consideration, the following process is defined to solve this:
        - We start by creating multiple dictionaries (confirmed_data, death_data, stringency_data,
        stringency_actual_data, stringency_legacy_data, stringency_legacy_disp_data) that stores 
        for each day the results of the confirmed_data, death_data, stringency_data, stringency_actual_data, 
        stringency_legacy_data, and stringency_legacy_disp_data.
        
        - Next, we loop through the keys and values for our json data which was returned as a 
        response from our api. The aim being to get the data for each day.
        
        - We then define lists that store for each day confirmedcases, deaths, stringency, actualstringency, 
        legacystringency, legacystringencydisp.
        
        - The keys of the json data are the dates while its value referes to all necessary data
        for that day including confirmed_data, death_data, stringency_data, stringency_actual_data, 
        stringency_legacy_data, and stringency_legacy_disp_data, which we want to derive. 
        To do this, we create another loop that goes through each country in each day and gets the 
        required data we need and stores them in their respective lists.
        
        - We also use the try except command to handle errors and insert np.nan in sections where we are unable
        to get the data we need.
    
    """
    # Store data inside frame json_data
    json_data = json
    
    # Store curated data for entire duration
    confirmed_data = {}
    death_data = {}
    stringency_data = {}
    stringency_actual_data = {}
    stringency_legacy_data = {}
    stringency_legacy_disp_data = {}
    count = 1
    for key1, value1 in json_data["data"].items():
        # Transform dates in format "YYYY-MM-DD" to "DDMonthYYYY"
        key1 = date_to_string_date_format(key1)
        
        # Store each day data
        code = []
        death = []
        confirmed = []
        stringency = []
        stringency_actual = []
        stringency_legacy = []
        stringency_legacy_disp = []
        for key2, value2 in value1.items():
            code.append(key2)
            # Dealing with missing entries for deaths
            try:
                death.append(value2["deaths"])
            except:
                death.append(np.nan)
            
            # Dealing with missing entries for confirmed cases
            try:
                confirmed.append(value2["confirmed"])
            except:
                confirmed.append(np.nan)
                
            # Dealing with missing entries for stringency
            try:
                stringency.append(value2["stringency"])
            except:
                stringency.append(np.nan)
                
            # Dealing with missing entries for actual stringency
            try:
                stringency_actual.append(value2["stringency_actual"])
            except:
                stringency_actual.append(np.nan)
                
            # Dealing with missing entries for legacy stringency
            try:
                stringency_legacy.append(value2["stringency_legacy"])
            except:
                stringency_legacy.append(np.nan)
            
            # Dealing with missing entries for stringency_legacy_disp
            try:
                stringency_legacy_disp.append(value2["stringency_legacy_disp"])
            except:
                stringency_legacy_disp.append(np.nan)
        
        # Storing the results in a dataframe
        confirmed_data[f"confirmed_cases - Day {count}"] = pd.DataFrame({"country_code": code, f"{key1}": confirmed})
        death_data[f"deaths - Day {count}"] = pd.DataFrame({"country_code": code, f"{key1}": death})
        stringency_data[f"stringency - Day {count}"] = pd.DataFrame({"country_code": code, f"{key1}": stringency})
        stringency_actual_data[f"stringency_actual_data - Day {count}"] = pd.DataFrame({"country_code": code, f"{key1}": stringency_actual})
        stringency_legacy_data[f"stringency_legacy_data - Day {count}"] = pd.DataFrame({"country_code": code, f"{key1}": stringency_legacy})
        stringency_legacy_disp_data[f"stringency_legacy_disp_data - Day {count}"] = pd.DataFrame({"country_code": code, f"{key1}": stringency_legacy_disp})
        
        # Increment the count value that counts the days
        count += 1
        
    # ---> Creating the final dataframe that merges the different dataframes from confirmed_data,
    # death_data, stringency_data, stringency_actual_data, stringency_legacy_data, stringency_legacy_disp_data
    data_store = [confirmed_data, 
                  death_data, 
                  stringency_data, 
                  stringency_actual_data, 
                  stringency_legacy_data,
                  stringency_legacy_disp_data]
    
    # Where all processed data is stored
    all_data = []
    
    # Looping through each dictionary in data_store to merge all days values for each of 
    # confirmed_data, death_data, stringency_data, stringency_actual_data, 
    # stringency_legacy_data, and stringency_legacy_disp_data.
    for each_data in data_store:
        count_dataframes = 1
        data = None
        for each_dataframe in each_data.values():
            if count_dataframes == 1:
                data = each_dataframe
            else:
                data = pd.merge(left = data, right = each_dataframe, how = "outer", on = "country_code")
            
            # Increment the death_count value that counts the number of death dataframes.
            count_dataframes += 1
        
        # Store final result in all_data
        all_data.append(data)
        
        # Clear values
        count_dataframes = 1
        data = None
    
    return all_data


def get_data_from_api(start_year: str, 
                      end_year: str,
                      name: str = "Data_OxCGRT"):
    # URL to retrieve data from
    url = f"https://covidtrackerapi.bsg.ox.ac.uk/api/v2/stringency/date-range/{start_year}/{end_year}"
    
    # Get data from API
    data_json = requests.get(url)
    # A status code of 200 is a HTTP Response representing successful retrieval of data using an API
    if data_json.status_code == 200:
        print("Successfully retrieved data")
        # Get the text body
        data_json_text = data_json.text
        # Get the data in json format
        json_data = data_json.json()
        # Using joblib to store the json format so we don't keep sending a request to the servers
        joblib.dump(json_data, f"../datasets/{name}")
        # Checking the time it took to get a response from the servers
        time_elapsed = data_json.elapsed
        # The encoding of the data response
        encoding = data_json.encoding
        # The status code recieved
        data_json_status_code = data_json.status_code
    
    else:
        print("Data retrieval failed.")
    
    # Results to return
    return data_json_text, json_data, time_elapsed, encoding, data_json_status_code


def date_to_string_date_format(date):
    # Split date at every occurence of a hyphen
    store = date.split("-")
    
    # Extract the year, month, and day
    year, month, day = store
    
    # A dictionary that stores the abbreviation of each integer representing a month
    string_month = {"01": "Jan",
                    "02": "Feb",
                    "03": "Mar",
                    "04": "Apr",
                    "05": "May",
                    "06": "Jun",
                    "07": "Jul",
                    "08": "Aug",
                    "09": "Sep",
                    "10": "Oct",
                    "11": "Nov",
                    "12": "Dec"}
    
    # Return stringed version of date
    return f"{day}{string_month[month]}{year}"


def set_value_missing_data(data: pd.DataFrame, 
                           country: str, 
                           country_column_name: str,
                           value: float,
                           method: str = None):
    # Store the data into a variable called dataframe which serves as a copy of the data
    dataframe = data
    # Set the index to the country name to allow us find the specified country row
    dataframe = dataframe.set_index(country_column_name)
    # Filter the data to just that country and use the fillna to fill missing values
    dataframe[dataframe.index == country] = dataframe[dataframe.index == country].fillna(value = value, method = method)
    # Resetting the index returnsthe copy with the country name back to being a column
    dataframe = dataframe.reset_index()
    # Return the copy of the data we worked on
    return dataframe


def count_daily_cases_ffill(data: pd.DataFrame) -> pd.DataFrame:
    # Store each rows processed data
    data_store = []   
    
    # Variables to be used within the loop
    confirmed_case_per_day = 0
    previous_case = 0
    confirmed_case = []

    # Loop through the dataset
    for key, value in data.iterrows():
        # Loop through each row in the dataset
        for each_value in value:
            # Handling the country_name and country_code by appending them directly
            # Else, we subtract each value from the previous value
            if len(confirmed_case) > 1:
                # This fix accounts for errors in our dataset where the cummulative drops.
                # This shouldn't be the case and hence we need to handle this problem.
                if previous_case > each_value:
                    each_value = previous_case
                confirmed_case_per_day = each_value - previous_case
                previous_case = each_value
                confirmed_case.append(confirmed_case_per_day) 
            else:
                confirmed_case.append(each_value)
        # Resetting index, replacing the values with the information in confirmedcases
        # and returning a pandas series.
        data_value = value.reset_index()
        data_value[key] = confirmed_case
        data_value = data_value.set_index("index").squeeze()
        
        # Store result in the general data store
        data_store.append(data_value)
        
        # Clear all variables used for storing information within the loop
        confirmed_case_per_day = 0
        previous_case = 0
        confirmed_case.clear()
    
    # Return clean dataframe
    return pd.DataFrame(data_store)


def count_daily_cases(data: pd.DataFrame,
                            method: str = "ffill") -> pd.DataFrame:
    # Store each rows processed data
    data_store = []   
    
    # Variables to be used within the loop
    confirmed_case_per_day = 0
    previous_case = 0
    confirmed_case = []

    # Loop through the dataset
    for key, value in data.iterrows():
        # Loop through each row in the dataset
        if method == "ffill":
            for each_value in value:
                # Handling the country_name and country_code by appending them directly
                # Else, we subtract each value from the previous value
                if len(confirmed_case) > 1:
                    # This fix accounts for errors in our dataset where the cummulative drops.
                    # This shouldn't be the case and hence we need to handle this problem.
                    if previous_case > each_value:
                        each_value = previous_case
                    confirmed_case_per_day = each_value - previous_case
                    previous_case = each_value
                    confirmed_case.append(confirmed_case_per_day) 
                else:
                    confirmed_case.append(each_value)
                    
            # Resetting index, replacing the values with the information in confirmedcases
            # and returning a pandas series.
            data_value = value.reset_index()
            data_value[key] = confirmed_case
            data_value = data_value.set_index("index").squeeze()
            
            # Store result in the general data store
            data_store.append(data_value)
            
            # Clear all variables used for storing information within the loop
            confirmed_case_per_day = 0
            previous_case = 0
            confirmed_case.clear()
                    
                    
        if method == "bfill":
            # Recreating the value store
            value_store = []
            
            # Country info
            data_values = []
            
            # Loopimng through each row to normalize the value ranges
            # ---> APPROACH EXPLAINED:
            #    We speak of two terminologies - an up-peak and a down-peak
            #
            # As we know, when dealing with the cummulative frequency, the line 
            # plotted from a cummulative frequency is called an OGIVE. This line 
            # is a continious line moving upward from left to right. If we have 
            # this continious upward movement in the data, followed by a down-peak,
            # we locate all parts of the data before this down-peak where values are 
            # greater than the down peak and fill them with the value of the down 
            # peak to normalize the OGIVE.
            #
            # Our steps towards achieving this are listed below.
            
            # Looping through the values
            for each_value in value:
                if len(data_values) > 1:
                    # This is where we highlight the down-peak
                    if previous_case > each_value:
                        # We loop through all the previous values we have stored to find values greater 
                        # than the down-peak so we can normalize them
                        for index, val in enumerate(value_store):
                            if val > each_value:
                                value_store[index] = each_value  
                    # Store the values
                    previous_case = each_value 
                    value_store.append(each_value)
                else:
                    data_values.append(each_value)
            
            data_values.extend(value_store)
            # Return value of previous_case to zero
            previous_case = 0
                                            
            for each_value in data_values:
                # Handling the country_name and country_code by appending them directly
                # Else, we subtract each value from the previous value
                if len(confirmed_case) > 1:
                    # This fix accounts for errors in our dataset where the cummulative drops.
                    # This shouldn't be the case and hence we need to handle this problem.
                    if previous_case > each_value:
                        each_value = previous_case
                    confirmed_case_per_day = each_value - previous_case
                    previous_case = each_value
                    confirmed_case.append(confirmed_case_per_day) 
                else:
                    confirmed_case.append(each_value)
            # Resetting index, replacing the values with the information in confirmedcases
            # and returning a pandas series.
            data_value = value.reset_index()
            data_value[key] = confirmed_case
            data_value = data_value.set_index("index").squeeze()
            
            # Store result in the general data store
            data_store.append(data_value)
            
            # Clear all variables used for storing information within the loop
            confirmed_case_per_day = 0
            previous_case = 0
            confirmed_case.clear()
    
    # Return clean dataframe
    return pd.DataFrame(data_store)


def drop_columns_in_range(data: pd.DataFrame, start: str, end: str):
    # Get data columns
    data_columns = data.columns
    
    # Store start and end index
    start_index = None
    end_index = None
    
    # Loop through the columns to get the index to be used  with iLoc
    for index, value in enumerate(data_columns):
        if value == start:
            start_index = index
        elif value == end:
            end_index = index
    
    # Using list comprehension to get a range of values between the start and end index.
    # We also account for index 0 and 1 representing the country name and country code
    # which we will like to return as well.
    index_data = [num for num in range(start_index, (end_index + 1))]
    index_data.insert(0, 0)
    index_data.insert(1, 1)
    
    # Return filtered data
    return data.iloc[:, index_data]
            
      
def categorize_deaths(row):
    if row < 100:
        return "Low"
    elif row < 1000:
        return "Moderate-Low"
    elif row < 5000:
        return "Average"
    elif row < 10000:
        return "Moderate-High"
    elif row < 50000:
        return "High"
    else:
        return "Extremely-High" 

def find_negative_daily_cases(dataset: pd.DataFrame):
    # Finding the differences and inserting the initial value back to the first 
    # part of the data
    column3 = dataset.iloc[:, 2]
    data = dataset.iloc[:, 2:].diff(axis = 1)
    data.iloc[:, 0] = column3
    
    # Store rows with negative values
    store = {}
    
    # Loop through the dataset
    for key, value in data.iterrows():
        # Loop through each row in the dataset
        if any(value < 0) == True:
            store[key] = value
    # Store the data as a dataframe, then transpose
    new_data = pd.DataFrame(store).T
    new_data = dataset.iloc[:, [0, 1]].join(new_data).dropna()

    return new_data
    
          