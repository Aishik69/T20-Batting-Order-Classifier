import pandas as pd
from sklearn.cluster import KMeans
from sklearn.preprocessing import MinMaxScaler

# 1. LOAD DATA
file_path = "india_t20_stats.csv"
print(f"📂 Loading {file_path}...")

try:
    df = pd.read_csv(file_path)
except FileNotFoundError:
    print("❌ File not found! Make sure 'india_t20_stats.csv' is in the folder.")
    exit()

# 2. DATA CLEANING (Crucial for ML)
# Remove '*' from Highest Score and convert to numeric
df['Highest Score (HS)'] = df['Highest Score (HS)'].astype(str).str.replace('*', '', regex=False)

# Convert columns to numeric, turning errors (like '-') into 0
numeric_cols = ['Matches Played', 'Innings Played', 'Total Runs', 'Highest Score (HS)',
                'Average', 'Strike Rate', 'Balls Faced', 'Fours', 'Sixes',
                'Centuries (100s)', 'Half-centuries (50s)']

for col in numeric_cols:
    df[col] = pd.to_numeric(df[col], errors='coerce').fillna(0)

# 3. FEATURE SELECTION
# We use these stats to decide the batting order
features = ['Average', 'Strike Rate', 'Total Runs', 'Balls Faced', 'Innings Played']
X = df[features]

# 4. NORMALIZATION
# ML works better when numbers are between 0 and 1
scaler = MinMaxScaler()
X_scaled = scaler.fit_transform(X)

# 5. K-MEANS CLUSTERING (The "Magic" Step)
# We ask for 4 clusters: Top, Mid, Low, Tail
kmeans = KMeans(n_clusters=4, random_state=42, n_init=10)
df['Cluster_Label'] = kmeans.fit_predict(X_scaled)

# 6. IDENTIFYING CLUSTERS (Mapping Numbers to Names)
# We calculate the average stats for each cluster to identify who is who
cluster_profile = df.groupby('Cluster_Label')[['Average', 'Total Runs']].mean()
print("\n📊 Cluster Profiles (to help us identify labels):")
print(cluster_profile)

# Logic to map Clusters to Batting Positions automatically:
# - Highest Average = Top Order
# - Lowest Average = Tailender
# - The remaining two: Higher runs is Mid Order, Lower is Low Order

sorted_clusters = cluster_profile.sort_values(by='Average', ascending=False).index

mapping = {
    sorted_clusters[0]: "Top Order",    # Rank 1: Best stats
    sorted_clusters[1]: "Mid Order",    # Rank 2
    sorted_clusters[2]: "Low Order",    # Rank 3
    sorted_clusters[3]: "Tailender"     # Rank 4: Worst batting stats
}

df['Batting Order Label'] = df['Cluster_Label'].map(mapping)

# 7. ADD NUMERIC TARGET VARIABLE 'y' (1, 2, 3, 4)
# ML models often prefer numbers over words
target_map = {
    "Top Order": 1,
    "Mid Order": 2,
    "Low Order": 3,
    "Tailender": 4
}
df['y_target'] = df['Batting Order Label'].map(target_map)

# 8. SAVE
output_file = "labeled_t20_data.csv"
df.to_csv(output_file, index=False)

print("\n" + "="*50)
print(f"✅ SUCCESS! Dataset labeled and saved as '{output_file}'")
print("="*50)
print("\nSample of the new labels:")
print(df[['Name', 'Average', 'Batting Order Label']].sample(10))