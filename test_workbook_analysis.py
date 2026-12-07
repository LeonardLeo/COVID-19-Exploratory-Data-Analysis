import unittest
import pandas as pd
from workbook_analysis import load,changes,reshape
class Tests(unittest.TestCase):
    def test_source(self):
        f=load();self.assertEqual(f.date.nunique(),110);self.assertFalse(f.duplicated(["country_code","date"]).any());self.assertEqual(f.confirmed_cases.isna().sum(),110)
    def test_gap_and_negative_correction(self):
        f=pd.DataFrame({"country_code":["A"]*4,"date":pd.to_datetime(["2020-01-01","2020-01-02","2020-01-04","2020-01-05"]),"confirmed_cases":[10,8,12,15],"confirmed_deaths":[0,0,1,1]})
        d=changes(f);self.assertEqual(d.confirmed_cases_daily.iloc[1],-2);self.assertTrue(pd.isna(d.confirmed_cases_daily.iloc[2]));self.assertEqual(d.confirmed_cases_daily.iloc[3],3)
    def test_crossings(self):
        from threshold_timing import crossing
        dates=pd.date_range("2020-01-01",periods=4)
        for values,status in [([0,20,100,101],"observed"),([100,101,102,103],"unbracketed"),([0,None,100,101],"unbracketed"),([0,1,2,3],"not_observed")]:
            date,actual=crossing(pd.Series(values,index=dates),100)
            self.assertEqual(actual,status)
            self.assertEqual(date,dates[2]) if status=="observed" else self.assertTrue(pd.isna(date))
        self.assertEqual(crossing(pd.Series([0,100],index=dates[[0,2]]),100)[1],"unbracketed")
    def test_timing_and_fixed_cohort(self):
        from threshold_timing import timing,sensitivity,coverage
        f=load()
        e=timing(f)
        self.assertEqual(len(e),187*9)
        self.assertFalse(e.duplicated(["country_code","case_threshold","policy_threshold"]).any())
        paired=e.dropna(subset=["days"])
        self.assertTrue((paired.days==(paired.policy_date-paired.case_date).dt.days).all())
        self.assertTrue((paired.case_status=="observed").all())
        self.assertTrue((paired.policy_status=="observed").all())
        for row in paired.itertuples():
            g=f[f.country_code.eq(row.country_code)].set_index("date")
            for date,column,limit in [(row.case_date,"confirmed_cases",row.case_threshold),(row.policy_date,"stringency",row.policy_threshold)]:
                self.assertGreaterEqual(g.loc[date,column],limit)
                self.assertLess(g.loc[date-pd.Timedelta(days=1),column],limit)
                self.assertFalse(g.loc[g.index<date,column].ge(limit).any())
        grid=sensitivity(e)
        self.assertEqual(grid.common_n.nunique(),1)
        self.assertGreater(grid.common_n.iloc[0],0)
        self.assertTrue((grid.common_n<=grid.n).all())
        sets=[set(g.country_code) for _,g in paired.groupby(["case_threshold","policy_threshold"])]
        shared=set.intersection(*sets)
        self.assertEqual(len(shared),grid.common_n.iloc[0])
        for row in grid.itertuples():
            subset=paired[(paired.case_threshold==row.case_threshold)&(paired.policy_threshold==row.policy_threshold)]
            self.assertEqual(subset[subset.country_code.isin(shared)].days.median(),row.common_median_days)
        daily,country=coverage(f)
        self.assertEqual(daily.complete.sum(),country.complete.sum())
        self.assertEqual(daily.complete.sum(),f[["confirmed_cases","confirmed_deaths","stringency"]].notna().all(axis=1).sum())
if __name__=="__main__":unittest.main()
