# -*- coding: utf-8 -*-
"""
Created on Sat Apr 20 18:02:37 2024

@author: lEO
"""

# Import Libraries
import numpy as np
import pandas as pd
import joblib

data = joblib.load("clean_confirmedcases")

# def get_daily_confirmedcases(data: pd.DataFrame):
#     for key, value in enumerate(data):


def count_daily_cases(data: pd.DataFrame) -> pd.DataFrame:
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
    
    return pd.DataFrame(data_store)

clean_data = count_daily_cases(data)