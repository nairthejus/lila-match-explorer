import streamlit as st
import pandas as pd
import pyarrow.parquet as pq
import plotly.express as px
import base64

# 🔧 Load image helper
def load_image_as_base64(path):
    with open(path, "rb") as f:
        encoded = base64.b64encode(f.read()).decode()
    return f"data:image/png;base64,{encoded}"

st.title("🎮 LILA Match Explorer")

st.write("Explore player movement on the map")

uploaded_files = st.file_uploader(
    "Upload parquet files",
    accept_multiple_files=True
)

if uploaded_files:
    dfs = []

    for file in uploaded_files:
        table = pq.read_table(file)
        df = table.to_pandas()

        df['event'] = df['event'].apply(
            lambda x: x.decode('utf-8') if isinstance(x, bytes) else x
        )

        dfs.append(df)

    combined_df = pd.concat(dfs, ignore_index=True)
    combined_df['ts'] = pd.to_numeric(combined_df['ts'], errors='coerce')

    # 🎯 Match selector
    match_ids = combined_df['match_id'].unique()
    selected_match = st.selectbox("Select Match", match_ids)

    match_df = combined_df[combined_df['match_id'] == selected_match].copy()
    match_df = match_df.dropna(subset=['ts'])

    # 🚨 Remove invalid timestamps
    match_df = match_df.dropna(subset=['ts'])

    # 🎬 Timeline / Playback (FINAL)

    min_time = int(match_df['ts'].min())
    max_time = int(match_df['ts'].max())
    st.write("Match Duration:", f"{(max_time - min_time)//60} minutes")

    if min_time == max_time:
        st.warning("Not enough time variation in this match to enable playback.")
        selected_time = max_time
    else:
        selected_time = st.slider(
            "Playback Timeline",
            min_value=min_time,
            max_value=max_time,
            value=max_time,
            step=1
        )

    # ⏱ Convert to elapsed time
    elapsed_seconds = selected_time - min_time

    minutes = elapsed_seconds // 60
    seconds = elapsed_seconds % 60

    st.write(f"Current Time: {minutes:02d}:{seconds:02d}")

    st.write("Event breakdown:", match_df['event'].value_counts())

    # 🎯 Event data (kills, deaths, loot, storm)
    event_df = match_df[
        match_df['event'].isin(['BotKill', 'BotKilled', 'Loot', 'StormDeath'])
    ].copy()


    # 🔥 Normalize event names
    event_mapping = {
        'BotKill': 'Kill',
        'BotKilled': 'Death',
        'Loot': 'Loot',
        'StormDeath': 'StormDeath'
    }

    event_df['event_clean'] = event_df['event'].map(event_mapping).fillna(event_df['event'])

    # 🎯 Mode selector
    mode = st.radio(
        "View Mode",
        ["All Players (Dots)", "Single Player (Path)", "Heatmap"]
    )

    # 🎯 Event filter
    selected_events = st.multiselect(
        "Filter Events",
        ["Kill", "Death", "Loot", "StormDeath"],
        default=["Kill", "Death", "Loot", "StormDeath"]
    )

    event_df = event_df[event_df['event_clean'].isin(selected_events)]
    event_df = event_df[event_df['ts'] <= selected_time]
    

    # 🎯 Filter movement events
    movement_df = match_df[
        (match_df['event'].isin(['Position', 'BotPosition']))
    ].copy()

    movement_df = movement_df[
        movement_df['ts'] <= selected_time
    ]


    # 📍 Coordinate mapping
    scale = 900
    origin_x = -370
    origin_z = -473

    def world_to_map(x, z):
        u = (x - origin_x) / scale
        v = (z - origin_z) / scale
        return u * 1000, (1 - v) * 1000

    movement_df[['px', 'py']] = movement_df.apply(
        lambda row: pd.Series(world_to_map(row['x'], row['z'])),
        axis=1
    )

    # 📍 Map event coordinates
    if not event_df.empty:
        event_df[['px', 'py']] = event_df.apply(
            lambda row: pd.Series(world_to_map(row['x'], row['z'])),
            axis=1
        )

    # 🖼 Load map
    img = load_image_as_base64("AmbroseValley_Minimap.png")

    import plotly.graph_objects as go

    # =========================
    # 🟢 MODE 1: ALL PLAYERS
    # =========================
    if mode == "All Players (Dots)":

        movement_df['type'] = movement_df['event'].apply(
            lambda x: 'Bot' if x == 'BotPosition' else 'Human'
        )

        fig = px.scatter(
            movement_df,
            x="px",
            y="py",
            color="type"
        )

    # =========================
    # 🔵 MODE 2: SINGLE PLAYER
    # =========================
    elif mode == "Single Player (Path)":

        player_ids = movement_df['user_id'].unique()
        selected_player = st.selectbox("Select Player", player_ids)

        player_df = movement_df[movement_df['user_id'] == selected_player]

        # Sort by time (VERY IMPORTANT for path)
        player_df = player_df.sort_values(by="ts")

        # =========================
        # 📊 PLAYER PERFORMANCE
        # =========================

        # Sort for calculations
        player_df_sorted = player_df.sort_values(by="ts")

        # Distance traveled
        player_df_sorted['dx'] = player_df_sorted['px'].diff()
        player_df_sorted['dy'] = player_df_sorted['py'].diff()
        player_df_sorted['distance'] = (player_df_sorted['dx']**2 + player_df_sorted['dy']**2)**0.5
        total_distance = player_df_sorted['distance'].sum()

        # Player-specific events
        player_events = event_df[event_df['user_id'] == selected_player]

        kills = len(player_events[player_events['event_clean'] == 'Kill'])
        deaths = len(player_events[player_events['event_clean'] == 'Death'])
        loot = len(player_events[player_events['event_clean'] == 'Loot'])
        storm_deaths = len(player_events[player_events['event_clean'] == 'StormDeath'])

        # Survival time
        if not player_df_sorted.empty:
            survival_time = player_df_sorted['ts'].max() - player_df_sorted['ts'].min()
        else:
            survival_time = 0

        # =========================
        # 📊 DISPLAY METRICS
        # =========================

        st.subheader("📊 Player Performance")

        col1, col2, col3, col4 = st.columns(4)

        col1.metric("Kills", kills)
        col2.metric("Deaths", deaths)
        col3.metric("Loot", loot)
        col4.metric("Storm Deaths", storm_deaths)

        st.metric("Distance Traveled", f"{total_distance:.2f}")
        st.metric("Survival Time", f"{survival_time}")

        fig = px.line(
            player_df,
            x="px",
            y="py"
        )

    # =========================
    # 🔥 MODE 3: HEATMAP
    # =========================
    elif mode == "Heatmap":

        heat_df = event_df

        if heat_df.empty:
            st.warning("No kill data available for heatmap.")
            fig = go.Figure()
        else:
            fig = go.Figure(
                data=go.Histogram2d(
                    x=heat_df['px'],
                    y=heat_df['py'],
                    colorscale='Hot',
                    nbinsx=20,
                    nbinsy=20,
                    showscale=True,
                    colorbar=dict(title="Event Density")
                )
            )

            fig.update_traces(opacity=0.8)

    # 🔥 Add event markers to map
    if mode != "Heatmap" and not event_df.empty:
        color_map = {
            'Kill': 'red',
            'Death': 'purple',
            'Loot': 'yellow',
            'StormDeath': 'blue'
        }

        for event_type in event_df['event_clean'].dropna().unique():
            df_subset = event_df[event_df['event_clean'] == event_type]

            fig.add_scatter(
                x=df_subset['px'],
                y=df_subset['py'],
                mode='markers',
                marker=dict(
                    size=8,
                    color=color_map.get(event_type, 'white')
                ),
                name=f"{event_type} ({len(df_subset)})"
            )

    # 🗺 Map layout (common for both modes)
    fig.update_layout(
        xaxis_title="Map X (East-West)",
        yaxis_title="Map Y (North-South)",
        xaxis=dict(range=[0, 1000], showgrid=False, zeroline=False),
        yaxis=dict(
            range=[1000, 0],
            showgrid=False,
            zeroline=False,
            scaleanchor="x",
            scaleratio=1
        ),
        images=[
            dict(
                source=img,
                xref="x",
                yref="y",
                x=0,
                y=0,
                sizex=1000,
                sizey=1000,
                sizing="stretch",
                layer="below"
            )
        ],
        title="Player Movement Visualization"
    )
    st.plotly_chart(fig)