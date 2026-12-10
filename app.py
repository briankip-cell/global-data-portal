import streamlit as st
import plotly.express as px
import pandas as pd

# 1. Page Configuration
st.set_page_config(
    page_title="Global Data Visualization Portal", 
    layout="wide",
    page_icon="🌍"
)
st.title("🌍 Global Development Data Portal")
st.markdown("Interactive dashboard showcasing all major visualization types using *Gapminder* data.")

# 2. Load Dataset (Built-in Plotly dataset - no external CSV file required!)
@st.cache_data
def load_data():
    try:
        return px.data.gapminder()
    except Exception as e:
        st.error(f"Error loading data: {e}")
        return pd.DataFrame()  # Return empty DataFrame if loading fails

df = load_data()

# Check if data loaded successfully
if df.empty:
    st.stop()

# 3. Sidebar Filters
st.sidebar.header("Filter Data")
selected_year = st.sidebar.slider(
    "Select Year",
    min_value=int(df["year"].min()),
    max_value=int(df["year"].max()),
    value=2007,
    step=5
)
selected_continents = st.sidebar.multiselect(
    "Select Continents",
    options=df["continent"].unique(),
    default=list(df["continent"].unique())  # Convert to list to avoid issues
)

# Handle case where no continents are selected
if not selected_continents:
    st.warning("Please select at least one continent.")
    st.stop()

# Filtered datasets
df_year = df[(df["year"] == selected_year) & (df["continent"].isin(selected_continents))]
df_continents = df[df["continent"].isin(selected_continents)]

# 4. Portal Layout Tabs for All Major Visualizations
tab1, tab2, tab3, tab4 = st.tabs([
    "📊 Comparison & Composition",
    "📈 Trends & Distributions",
    "🔬 Relationships",
    "🗺️ Geospatial Map & Data"
])

# --- TAB 1: COMPARISON & COMPOSITION ---
with tab1:
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Bar Chart (Comparison)")
        if not df_year.empty:
            top_10 = df_year.nlargest(10, "gdpPercap")
            fig_bar = px.bar(  # FIX: Changed px_10 to px.bar
                top_10, x="gdpPercap", y="country", orientation="h",
                color="continent", title=f"Top 10 Countries by GDP per Capita ({selected_year})",
                labels={"gdpPercap": "GDP per Capita ($)", "country": "Country"}
            )
            fig_bar.update_layout(yaxis={'categoryorder': 'total ascending'})
            st.plotly_chart(fig_bar, use_container_width=True)
        else:
            st.info("No data available for the selected filters.")

    with col2:
        st.subheader("Treemap (Composition)")  # FIX: Missing opening bracket and function name
        if not df_year.empty:
            fig_tree = px.treemap(
                df_year, path=["continent", "country"], values="pop",
                color="lifeExp", color_continuous_scale="Viridis",
                title=f"Global Population Share & Life Expectancy ({selected_year})"
            )
            st.plotly_chart(fig_tree, use_container_width=True)
        else:
            st.info("No data available for the selected filters.")

# --- TAB 2: TRENDS & DISTRIBUTIONS ---  # FIX: Added closing bracket
with tab2:  # FIX: Changed line chart colon to proper tab2
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Line Chart (Time Trend)")
        if not df_continents.empty:
            # FIX: Fixed groupby - was missing the closing parenthesis and had typo in variable name
            trend_df = df_continents.groupby(["year", "continent"])["lifeExp"].mean().reset_index()
            fig_line = px.line(
                trend_df, x="year", y="lifeExp", color="continent", markers=True,
                title="Average Life Expectancy Over Time",
                labels={"lifeExp": "Avg Life Expectancy (Years)", "year": "Year"}
            )
            st.plotly_chart(fig_line, use_container_width=True)
        else:
            st.info("No data available for the selected filters.")

    with col2:
        st.subheader("Box & Violin Plot (Distribution)")
        if not df_year.empty:
            fig_box = px.box(
                df_year, x="continent", y="lifeExp", color="continent", points="all",
                title=f"Life Expectancy Spread by Continent ({selected_year})",
                labels={"lifeExp": "Life Expectancy (Years)", "continent": "Continent"}
            )
            st.plotly_chart(fig_box, use_container_width=True)
        else:
            st.info("No data available for the selected filters.")

# --- TAB 3: RELATIONSHIPS ---
with tab3:
    st.subheader("Bubble Scatter Plot (Multi-Variable Relationship)")
    if not df_year.empty:
        fig_scatter = px.scatter(
            df_year, x="gdpPercap", y="lifeExp", size="pop", color="continent",
            hover_name="country", log_x=True, size_max=60,
            title=f"Wealth vs. Health vs. Population ({selected_year})",  # FIX: Fixed title parameter name
            labels={"gdpPercap": "GDP per Capita (Log Scale)", "lifeExp": "Life Expectancy (Years)"}
        )
        st.plotly_chart(fig_scatter, use_container_width=True)
    else:
        st.info("No data available for the selected filters.")

# --- TAB 4: GEOSPATIAL & RAW DATA ---
with tab4:
    st.subheader("Choropleth World Map (Geospatial)")
    if not df_year.empty:
        fig_map = px.choropleth(
            df_year, locations="iso_alpha", color="lifeExp",
            hover_name="country", color_continuous_scale=px.colors.sequential.Plasma,
            title=f"Global Life Expectancy Map ({selected_year})"
        )
        st.plotly_chart(fig_map, use_container_width=True)
    else:
        st.info("No data available for the selected filters.")
    
    with st.expander("View Underlying Data Table"):
        if not df_year.empty:  # FIX: Added missing colon
            st.dataframe(df_year, use_container_width=True)
        else:
            st.info("No data to display.")