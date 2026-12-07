"""Observed threshold timing and sensitivity in the historical workbook."""
import json
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from matplotlib.colors import TwoSlopeNorm

CASE_LEVELS = (50, 100, 200)
POLICY_LEVELS = (40, 50, 60)

def crossing(series, threshold):
    """First recorded value at/above threshold, bracketed by consecutive reports."""
    s = series.sort_index()
    hit = s[s.ge(threshold)]
    if hit.empty:
        return pd.NaT, "not_observed"
    date = hit.index[0]
    prev = date - pd.Timedelta(days=1)
    if prev not in s.index or pd.isna(s.loc[prev]):
        return pd.NaT, "unbracketed"
    if s.loc[prev] >= threshold:
        raise ValueError("Inconsistent threshold crossing")
    return date, "observed"

def timing(frame):
    rows = []
    for code, group in frame.groupby("country_code", sort=True):
        g = group.set_index("date").sort_index()
        cases = {x: crossing(g.confirmed_cases, x) for x in CASE_LEVELS}
        policy = {x: crossing(g.stringency, x) for x in POLICY_LEVELS}
        for a, (cd, cs) in cases.items():
            for b, (pd_, ps) in policy.items():
                days = (pd_ - cd).days if cs == ps == "observed" else np.nan
                rows.append((code, g.country_name.iloc[0], a,b,cd,pd_,cs,ps,days))
    return pd.DataFrame(rows, columns=["country_code","country_name","case_threshold",
        "policy_threshold","case_date","policy_date","case_status","policy_status","days"])

def sensitivity(events):
    paired = events.dropna(subset=["days"])
    common = paired.groupby("country_code").size()
    common = common[common.eq(len(CASE_LEVELS)*len(POLICY_LEVELS))].index
    rows = []
    for a in CASE_LEVELS:
        for b in POLICY_LEVELS:
            sub = paired[(paired.case_threshold==a)&(paired.policy_threshold==b)]
            fixed = sub[sub.country_code.isin(common)]
            rows.append({"case_threshold":a,"policy_threshold":b,"n":len(sub),
                "median_days":sub.days.median(),"common_n":len(fixed),
                "common_median_days":fixed.days.median()})
    return pd.DataFrame(rows)

def coverage(frame):
    f = frame.copy()
    cols = ["confirmed_cases","confirmed_deaths","stringency"]
    f["all_reported"] = f[cols].notna().all(axis=1)
    daily = f.groupby("date").agg(codes=("country_code","nunique"),
        complete=("all_reported","sum"), cases=("confirmed_cases","count"),
        deaths=("confirmed_deaths","count"), policy=("stringency","count"))
    country = f.groupby("country_code").agg(country_name=("country_name","first"),
        days=("date","nunique"), complete=("all_reported","sum"),
        cases=("confirmed_cases","count"),deaths=("confirmed_deaths","count"),
        policy=("stringency","count"))
    return daily, country

PAPER="#f6f3eb"
INK="#22323b"
RUST="#9d4937"
BLUE="#365e79"

def style(ax):
    ax.set_facecolor(PAPER)
    ax.spines[["top","right"]].set_visible(False)
    ax.spines[["left","bottom"]].set_color("#c9c7bf")
    ax.tick_params(colors=INK,labelsize=10)
    ax.grid(axis="y",color="#dcd9d0",lw=.7)
    ax.set_axisbelow(True)

def render(events, grid, daily, out):
    primary=events[(events.case_threshold==100)&(events.policy_threshold==50)]
    eligible=primary.dropna(subset=["days"])
    fig=plt.figure(figsize=(13,8),facecolor=PAPER)
    fig.text(.07,.94,"EARLY PANDEMIC  /  22 JAN – 10 MAY 2020",fontsize=12,color=RUST,weight="bold")
    fig.text(.07,.875,"When did cases and policy cross their thresholds?",fontsize=24,color=INK,weight="bold")
    fig.text(.07,.83,"First observed crossing of 100 reported cases and a stringency score of 50.",fontsize=12,color=INK)
    ax=fig.add_axes([.09,.20,.44,.56]); style(ax)
    if len(eligible):
        lo=min(eligible.case_date.min(),eligible.policy_date.min())
        hi=max(eligible.case_date.max(),eligible.policy_date.max())
        ax.plot([lo,hi],[lo,hi],color="#7a7770",ls="--",lw=1)
        for mask,color,label in [(eligible.days.lt(0),BLUE,"Policy earlier"),(eligible.days.eq(0),"#77746d","Same day"),(eligible.days.gt(0),RUST,"Policy later")]:
            sub=eligible[mask]
            ax.scatter(sub.case_date,sub.policy_date,s=25,c=color,alpha=.75,label=label,edgecolors="none")
        ax.legend(loc="upper left",frameon=False,fontsize=9)
    ax.xaxis.set_major_locator(mdates.WeekdayLocator(interval=3))
    ax.yaxis.set_major_locator(mdates.WeekdayLocator(interval=3))
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%d %b"))
    ax.yaxis.set_major_formatter(mdates.DateFormatter("%d %b"))
    ax.tick_params(axis="x",rotation=25)
    ax.set_xlabel("Date of 100 reported cases",color=INK)
    ax.set_ylabel("Date of stringency 50",color=INK)
    ax.set_title(f"{len(eligible)} country codes with both crossings",loc="left",fontsize=13,weight="bold",color=INK,pad=12)
    ax2=fig.add_axes([.62,.35,.31,.40])
    matrix=grid.pivot(index="policy_threshold",columns="case_threshold",values="common_median_days").reindex(index=POLICY_LEVELS,columns=CASE_LEVELS)
    vals=matrix.to_numpy()
    bound=max(1,float(np.nanmax(abs(vals)))) if np.isfinite(vals).any() else 1
    ax2.imshow(vals,cmap="RdBu_r",norm=TwoSlopeNorm(vmin=-bound,vcenter=0,vmax=bound),aspect="auto")
    ax2.set_xticks(range(3),CASE_LEVELS); ax2.set_yticks(range(3),POLICY_LEVELS)
    ax2.set_xlabel("Reported case threshold");ax2.set_ylabel("Stringency threshold")
    for i in range(3):
        for j in range(3):
            v=vals[i,j]
            ax2.text(j,i,f"{v:+.1f}" if np.isfinite(v) else "N/A",ha="center",va="center",fontsize=14,weight="bold",color="white" if np.isfinite(v) and abs(v)>.65*bound else INK)
    ax2.set_title("Median days on a fixed cohort",fontsize=13,weight="bold",loc="left",pad=12,color=INK)
    ax2.spines[:].set_visible(False)
    n=int(grid.common_n.iloc[0])
    fig.text(.62,.24,f"{n} codes eligible at all nine threshold pairs.\nNegative = policy earlier; positive = policy later.",fontsize=11,color=INK,linespacing=1.5)
    fig.text(.07,.075,"Crossings require a below-threshold report on the previous day; points can overlap.\nObserved timing is not an estimate of policy effectiveness or actual infection onset.",fontsize=10,color=INK,linespacing=1.5)
    fig.savefig(out/"threshold_timing.png",dpi=160,facecolor=PAPER);plt.close(fig)
    fig,ax=plt.subplots(figsize=(12,5.5),facecolor=PAPER)
    fig.subplots_adjust(left=.09,right=.95,top=.72,bottom=.23)
    style(ax)
    fig.text(.09,.92,"REPORTING COVERAGE",fontsize=11,color=RUST,weight="bold")
    fig.text(.09,.82,"Daily reporting gaps in the historical workbook",fontsize=23,color=INK,weight="bold")
    missing=daily.codes-daily.complete
    ax.fill_between(daily.index,0,missing,color="#dfc5b3",alpha=.75)
    ax.plot(daily.index,missing,color=RUST,lw=2,label="At least one indicator missing")
    ax.plot(daily.index,daily.codes-daily.policy,color=BLUE,lw=1.3,ls="--",label="Stringency missing")
    from matplotlib.ticker import MaxNLocator
    ax.yaxis.set_major_locator(MaxNLocator(integer=True))
    ax.set_ylim(0, max(1, int(missing.max())+1));ax.set_ylabel("Country codes")
    ax.xaxis.set_major_locator(mdates.WeekdayLocator(interval=2));ax.xaxis.set_major_formatter(mdates.DateFormatter("%d %b"))
    ax.legend(loc="upper left",frameon=False)
    fig.text(.09,.09,"Complete means cases, deaths and stringency are all reported. A zero is a reported value.",fontsize=11,color=INK)
    fig.savefig(out/"panel_coverage.png",dpi=160,facecolor=PAPER);plt.close(fig)

def run_timing(frame, out):
    events=timing(frame); grid=sensitivity(events); daily,country=coverage(frame)
    events.to_csv(out/"threshold_crossings.csv",index=False)
    grid.to_csv(out/"threshold_sensitivity.csv",index=False)
    daily.to_csv(out/"panel_coverage.csv")
    country.to_csv(out/"country_coverage.csv")
    primary=events[(events.case_threshold==100)&(events.policy_threshold==50)]
    d=primary.days.dropna()
    summary={"eligible":len(d),"earlier":int(d.lt(0).sum()),"same_day":int(d.eq(0).sum()),
        "later":int(d.gt(0).sum()),"median_days":float(d.median()) if len(d) else None,
        "case_status":primary.case_status.value_counts().to_dict(),
        "policy_status":primary.policy_status.value_counts().to_dict(),
        "fixed_cohort":int(grid.common_n.iloc[0]),
        "complete_rows":int(daily.complete.sum()),"min_complete_codes":int(daily.complete.min()),
        "max_complete_codes":int(daily.complete.max()),
        "sensitivity":json.loads(grid.to_json(orient="records"))}
    (out/"timing_summary.json").write_text(json.dumps(summary,indent=2,allow_nan=False)+"\n")
    print("TIMING_SUMMARY "+json.dumps(summary,allow_nan=False),flush=True)
    render(events,grid,daily,out)
