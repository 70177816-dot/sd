
import streamlit as st
import geopandas as gpd
import plotly.express as px
import folium
from streamlit_folium import st_folium
from folium.plugins import MarkerCluster

st.set_page_config(page_title="GIS Analytics Pro", layout="wide")

st.markdown("""
<style>

.stApp{
background:#0B1220;
}

.main .block-container{
padding-top:1rem;
max-width:95%;
}

h1{
color:#F8FAFC;
font-size:3rem;
font-weight:800;
            font-family: 
}

h2,h3{
color:#E2E8F0;
font-weight:700;
}

section[data-testid="stSidebar"]{
background:#111827;
}

div[data-testid="stMetric"]{
background:#172033;
border-radius:16px;
padding:18px;
border:1px solid rgba(148,163,184,.15);
}

</style>
""", unsafe_allow_html=True)

st.markdown("""
<h1>
OpenStreetMap GIS Intelligence
</h1>
""", unsafe_allow_html=True)

st.caption(
"Spatial Analytics & Infrastructure Monitoring"
)

@st.cache_data
def load_data(layer_name):
    file_map = {
        "Roads":"roads_sample.geojson",
        "Buildings":"buildings_sample.geojson",
        "Railways":"railways_sample.geojson",
        "Waterways":"waterways_sample.geojson"
    }
    return gpd.read_file(
    file_map[layer_name],
    engine="pyogrio"
)

st.sidebar.header("Filters")

layer_choice = st.sidebar.selectbox(
    "Layer",
    ["Roads","Buildings","Railways","Waterways"]
)

gdf = load_data(layer_choice)
chart_df = gdf.copy()

if "fclass" in gdf.columns:
    options = sorted(gdf["fclass"].dropna().unique())
    selected_type = st.sidebar.selectbox("Feature Type", options)
    filtered_gdf = gdf[gdf["fclass"] == selected_type]
else:
    filtered_gdf = gdf
    selected_type = "All"

quality = round(
(1 - filtered_gdf.isnull().sum().sum() /
max(filtered_gdf.shape[0] * filtered_gdf.shape[1],1))*100,2)
st.markdown("---")

st.subheader("Overview")

st.markdown(
f"""
Layer Selected: {layer_choice}
"""
)
c1,c2,c3,c4,c5 = st.columns(5)
c1.metric("Features", len(filtered_gdf))
c2.metric("Columns", len(filtered_gdf.columns))
c3.metric("Layer", layer_choice)
c4.metric("Type", str(selected_type))
c5.metric("Quality %", quality)

left,right = st.columns([3,1])

with left:
    st.subheader("Map")

    bounds = filtered_gdf.total_bounds
    center = [
        (bounds[1]+bounds[3])/2,
        (bounds[0]+bounds[2])/2
    ]

    m = folium.Map(location=center, tiles="CartoDB dark_matter")

    folium.GeoJson(
        filtered_gdf.head(5000),
        style_function=lambda x:{
            "color":"#38BDF8",
            "weight":2,
            "fillOpacity":0.4
        }
    ).add_to(m)

    cluster = MarkerCluster().add_to(m)

    for _,row in filtered_gdf.head(300).iterrows():
        try:
            c = row.geometry.centroid
            folium.Marker([c.y,c.x]).add_to(cluster)
        except:
            pass

    m.fit_bounds([
        [bounds[1],bounds[0]],
        [bounds[3],bounds[2]]
    ])

    st_folium(m,height=650,use_container_width=True)

with right:
    st.subheader("Summary")
    st.metric("Records", len(filtered_gdf))
    st.metric("Attributes", len(filtered_gdf.columns))
st.markdown("---")
st.subheader("Analytics")
if "fclass" in chart_df.columns:

    counts = chart_df["fclass"].value_counts().head(10)

    col1,col2 = st.columns(2)

    with col1:
        fig = px.bar(
            x=counts.values,
            y=counts.index,
            orientation="h",
            color=counts.values,
            color_continuous_scale="Blues",
            title="Top Categories"
        )
        fig.update_layout(paper_bgcolor="#050816",plot_bgcolor="#050816",font_color="white")
        st.plotly_chart(fig,use_container_width=True)

    with col2:
        fig = px.pie(
names=counts.index,
values=counts.values,
hole=0.7,
title="Category Share",
color_discrete_sequence=[
"#4EB9E7",
        "#36D0E1",
        "#57D7D5",
        "#07B4E9",
        "#44D8EF"
]
)
        fig.update_layout(paper_bgcolor="#050816",font_color="white")
        st.plotly_chart(fig,use_container_width=True)
        fig.update_traces(
textinfo="percent+label"
)

    col3,col4 = st.columns(2)

    with col3:
        fig = px.line(
            x=counts.index,
            y=counts.cumsum(),
            markers=True,
            title="Cumulative Trend"
        )
        fig.update_layout(paper_bgcolor="#050816",plot_bgcolor="#050816",font_color="white")
        st.plotly_chart(fig,use_container_width=True)

    with col4:
        fig = px.area(
            x=counts.index,
            y=counts.values,
            title="Density"
        )
        fig.update_layout(paper_bgcolor="#050816",plot_bgcolor="#050816",font_color="white")
        st.plotly_chart(fig,use_container_width=True)

    tree_df = counts.reset_index()
    tree_df.columns = ["Category","Count"]

    col5,col6 = st.columns(2)

    with col5:
        fig = px.treemap(tree_df,path=["Category"],values="Count",color="Count",color_continuous_scale="Teal")
        fig.update_layout(paper_bgcolor="#050816",font_color="white")
        st.plotly_chart(fig,use_container_width=True)

    with col6:
        fig = px.sunburst(tree_df,path=["Category"],values="Count",color="Count",color_continuous_scale="Blues")
        fig.update_layout(paper_bgcolor="#050816",font_color="white")
        st.plotly_chart(fig,use_container_width=True)

nulls = filtered_gdf.isnull().sum()

fig = px.bar(x=nulls.index,y=nulls.values,title="Missing Values")
fig.update_layout(paper_bgcolor="#050816",plot_bgcolor="#050816",font_color="white")
st.plotly_chart(fig,use_container_width=True)

st.markdown("---")

with st.expander(
"View Raw Dataset"
):
    st.dataframe(filtered_gdf.head(300), use_container_width=True)
