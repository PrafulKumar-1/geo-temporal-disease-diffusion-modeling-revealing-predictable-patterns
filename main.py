import pandas as pd
import geopandas as gpd
import matplotlib.pyplot as plt
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
import numpy as np
from shapely.geometry import Point
import contextily as ctx

# Synthetic Data Generation
np.random.seed(42)  # for reproducibility

# Number of counties
n_counties = 50

# Generate random coordinates (latitude and longitude)
latitude = np.random.uniform(30, 50, n_counties)
longitude = np.random.uniform(-100, -70, n_counties)

# Generate random socio-economic factors
population = np.random.randint(10000, 1000000, n_counties)
median_income = np.random.randint(30000, 80000, n_counties)
mobility = np.random.rand(n_counties)  # scaled 0-1

# Generate random COVID-19 case data over time (e.g., 10 time steps)
time_steps = 10
cases = np.random.randint(0, 100, size=(n_counties, time_steps))

# Create a Pandas DataFrame
data = pd.DataFrame({
    'latitude': latitude,
    'longitude': longitude,
    'population': population,
    'median_income': median_income,
    'mobility': mobility
})

# Add COVID-19 case data
for t in range(time_steps):
    data[f'cases_t{t}'] = cases[:, t]

# Create geometry column for GeoDataFrame
data['geometry'] = [Point(xy) for xy in zip(data['longitude'], data['latitude'])]

# Convert Pandas DataFrame to GeoDataFrame
gdf = gpd.GeoDataFrame(data, geometry='geometry', crs="EPSG:4326")

# Feature Engineering (example: calculate case growth rate)
gdf['case_growth'] = (gdf['cases_t9'] - gdf['cases_t0']) / gdf['cases_t0']
gdf['case_growth'] = gdf['case_growth'].replace([np.inf, -np.inf], 0) # Handle division by zero

# Data Scaling
features_for_clustering = ['population', 'median_income', 'mobility', 'case_growth']
scaler = StandardScaler()
scaled_features = scaler.fit_transform(gdf[features_for_clustering])

# Clustering (K-Means)
kmeans = KMeans(n_clusters=3, random_state=42, n_init=10) # Explicitly set n_init
gdf['cluster'] = kmeans.fit_predict(scaled_features)

# Geospatial Visualization
fig, ax = plt.subplots(figsize=(12, 8))
gdf.plot(column='cluster', legend=True, ax=ax, cmap='viridis')
ctx.add_basemap(ax, crs=gdf.crs, source=ctx.providers.CartoDB.Voyager)
ax.set_title('COVID-19 Diffusion Clusters')
ax.set_xlabel('Longitude')
ax.set_ylabel('Latitude')
plt.savefig("covid_clusters.png") # save the figure
plt.close(fig)

# Basic Analysis (example: cluster statistics)
cluster_stats = gdf.groupby('cluster')[['population', 'median_income', 'mobility', 'case_growth']].mean()
print(cluster_stats)