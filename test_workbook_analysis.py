import unittest
import pandas as pd
from workbook_analysis import load,changes,reshape
class Tests(unittest.TestCase):
    def test_source(self):
        f=load();self.assertEqual(f.date.nunique(),110);self.assertFalse(f.duplicated(["country_code","date"]).any());self.assertEqual(f.confirmed_cases.isna().sum(),110)
    def test_gap_and_negative_correction(self):
        f=pd.DataFrame({"country_code":["A"]*4,"date":pd.to_datetime(["2020-01-01","2020-01-02","2020-01-04","2020-01-05"]),"confirmed_cases":[10,8,12,15],"confirmed_deaths":[0,0,1,1]})
        d=changes(f);self.assertEqual(d.confirmed_cases_daily.iloc[1],-2);self.assertTrue(pd.isna(d.confirmed_cases_daily.iloc[2]));self.assertEqual(d.confirmed_cases_daily.iloc[3],3)
if __name__=="__main__":unittest.main()
