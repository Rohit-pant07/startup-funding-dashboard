"""Run with streamlit run data.py."""
import altair as alt
import pandas as pd
import streamlit as st

from funding import CSV, history, investor_index, load_data, timeline

TEAL = "#0D9488"
BLUE = "#5475D9"


@st.cache_data
def dataset(modified_time):
    """The modification time changes the cache key when the CSV is replaced."""
    df = load_data()
    return df, investor_index(df)


def money(value):
    if pd.isna(value):
        return "—"
    if 0 < value < 0.001:
        return "< ₹0.001 cr"
    return "₹" + f"{value:,.3f}".rstrip("0").rstrip(".") + " cr"


def metrics(items):
    for col, (label, value) in zip(st.columns(len(items)), items):
        col.metric(label, value)


def trend(df, monthly=False):
    freq = "MS" if monthly else "YS"
    data = timeline(df, freq)
    if data.empty:
        st.info("No dated rounds to chart.")
        return
    data["Period"] = data.date.dt.strftime("%b %Y" if monthly else "%Y")
    left, right = st.columns(2)
    for col, field, label, color in [
        (left, "Amount", "Reported funding (₹ cr)", TEAL),
        (right, "Rounds", "Funding rounds", BLUE)
    ]:
        with col:
            st.subheader(label)
            if data[field].isna().all():
                st.info("No amounts reported for this selection.")
                continue
            axis = alt.Axis(labelAngle=-45 if monthly else 0,
                            values=data.Period.tolist()[::max(1, len(data) // 8)])
            chart = alt.Chart(data).mark_bar(color=color, cornerRadiusTopLeft=3,
                                             cornerRadiusTopRight=3).encode(
                x=alt.X("Period:O", sort=data.Period.tolist(), title=None, axis=axis),
                y=alt.Y(field + ":Q", title=None, axis=alt.Axis(format="~s", tickMinStep=1)
                        if field == "Rounds" else alt.Axis(format="~s")),
                tooltip=["Period:O", alt.Tooltip(field + ":Q", title=label,
                                                 format=",d" if field == "Rounds" else ",.3f")]
            ).properties(height=230)
            st.altair_chart(chart, use_container_width=True)


def ranking(df, column, title, by_amount):
    grouped = df.groupby(column)
    values = grouped.amount.sum(min_count=1) if by_amount else grouped.size()
    top = values.dropna().nlargest(5).rename("value").reset_index()
    st.subheader(title)
    if top.empty:
        st.info("No reported amounts. Switch to round count to see activity.")
        return
    label = "Reported funding (₹ cr)" if by_amount else "Rounds"
    chart = alt.Chart(top).mark_bar(color=TEAL if by_amount else BLUE).encode(
        y=alt.Y(column + ":N", sort="-x", title=None, axis=alt.Axis(labelLimit=175)),
        x=alt.X("value:Q", title=label, axis=alt.Axis(tickMinStep=1) if not by_amount else alt.Axis()),
        tooltip=[alt.Tooltip(column + ":N", title=title),
                 alt.Tooltip("value:Q", title=label, format=",.3f" if by_amount else ",d")]
    ).properties(height=175)
    st.altair_chart(chart, use_container_width=True)


def show_history(df):
    st.divider()
    st.subheader("Funding history")
    st.caption("Newest first · Blank amounts are unreported. Investor text is shown as recorded.")
    rows = history(df)
    st.dataframe(rows, hide_index=True, use_container_width=True,
                 column_config={"Date": st.column_config.DateColumn(format="DD MMM YYYY"),
                                "Amount (₹ cr)": st.column_config.NumberColumn(format="%.3f")})
    st.download_button("Download these rounds as CSV",
                       rows.to_csv(index=False, date_format="%Y-%m-%d").encode("utf-8-sig"),
                       "funding_rounds.csv", "text/csv")


def main():
    st.set_page_config(page_title="Startup Funding · India", page_icon="📊", layout="wide")
    df, investors = dataset(CSV.stat().st_mtime_ns)
    st.sidebar.title("Startup Funding")
    page = st.sidebar.selectbox("View", ["Overview", "Startup", "Investors"])
    if page == "Startup":
        options = sorted(df.startup.unique(), key=str.casefold)
        name = st.sidebar.selectbox("Select a startup", options,
                                    index=options.index("Swiggy") if "Swiggy" in options else 0)
        selected = df[df.startup == name]
    elif page == "Investors":
        name = st.sidebar.selectbox("Select an investor", list(investors),
                                    index=list(investors).index("Accel Partners")
                                    if "Accel Partners" in investors else 0)
        selected = df.loc[investors[name]]
    else:
        name = "India’s startup funding"
        selected = df

    years = sorted(df.date.dt.year.dropna().astype(int).unique().tolist())
    year = st.sidebar.selectbox("Funding year", ["All years"] + years)
    if year != "All years":
        selected = selected[selected.date.dt.year == year]
    st.sidebar.divider()
    st.sidebar.caption(f"Local dataset · {df.date.min():%d %b %Y} – {df.date.max():%d %b %Y}")
    st.sidebar.caption("Amounts in ₹ crore. Zero or missing amounts count as unreported. "
                       "Each row counts as one round. First and last years are partial.")
    st.caption(f"INDIA   /   {page.upper()}   /   {str(year).upper()}")
    st.title(name)
    if selected.empty:
        st.info("No rounds match this year. Select All years or choose another year.")
        return

    amount = selected.amount
    total = amount.sum(min_count=1)
    if page == "Investors":
        st.caption("Amounts cover entire rounds involving this investor. Individual contributions are unknown.")
    elif page == "Startup":
        latest = selected.iloc[0]
        st.caption(f"{latest['vertical']} · {latest['city']} · Latest matching round {latest['date']:%d %b %Y}")

    items = [("Reported funding" if page != "Investors" else "Reported round value", money(total)),
             ("Funding rounds", f"{len(selected):,}"), ("Largest round", money(amount.max()))]
    if page == "Startup":
        participants = investor_index(selected)
        items.append(("Investor labels", len(participants)))
    else:
        items.append(("Startups", f"{selected.startup.nunique():,}"))
    metrics(items)
    st.caption(f"{amount.count():,} of {len(selected):,} rounds have reported amounts. "
               f"Average reported round · {money(amount.mean())}")
    st.divider()
    monthly = page == "Overview" or year != "All years"
    st.caption("MONTHLY ACTIVITY" if monthly else "YEARLY ACTIVITY")
    trend(selected, monthly)
    if page == "Startup":
        st.subheader("Investors by participation")
        if participants:
            counts = pd.DataFrame([(key, len(ids)) for key, ids in participants.items()],
                                  columns=["Investor", "Rounds"]).sort_values("Rounds", ascending=False)
            st.dataframe(counts, hide_index=True, use_container_width=True)
        else:
            st.info("No named investors for this selection.")
    else:
        st.divider()
        by_amount = st.radio("Rank top five by", ["Round count", "Reported funding"],
                             horizontal=True) == "Reported funding"
        for pair in [[("startup", "Startups"), ("vertical", "Sectors")],
                     [("city", "Cities"), ("round", "Round types")]]:
            for col, (field, label) in zip(st.columns(2), pair):
                with col:
                    ranking(selected, field, label, by_amount)
        if page == "Overview":
            st.caption(f"{len(investor_index(selected)):,} unique investor labels after splitting and trimming names.")
    show_history(selected)


if __name__ == "__main__":
    main()
