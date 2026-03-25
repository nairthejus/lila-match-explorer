# Level Flow Explorer

A visual analytics tool to understand player movement, combat zones, and spatial behavior across a battle royale map.

---

## Overview

Level Flow Explorer helps analyze how players move, interact, and engage within a game map.
It enables designers and analysts to uncover high-traffic zones, combat hotspots, and player journeys over time.

This version focuses specifically on the **Ambrose Valley map**, allowing for deeper exploration and more accurate spatial analysis rather than spreading effort across multiple maps.

---

## Uploading Match Data

To use the tool, upload the provided parquet match data files directly within the app.

### Steps:

1. Launch the app
2. Use the **file uploader** at the top of the interface
3. Upload one or more `.parquet` files
4. Select a match from the dropdown to begin exploration

### Notes:

* The tool is designed to work with the provided dataset format
* Multiple files can be uploaded to explore different matches
* Data is processed locally within the app session
* Please ensure the uploaded data corresponds to an Ambrose Valley match

This approach allows flexible exploration without requiring pre-loaded datasets.

---

## Key Features

* **Minimap Visualization (Ambrose Valley)**
  Player positions are mapped accurately onto the Ambrose Valley minimap using world coordinates

* **Player Journey Tracking**
  Visualize movement paths or view all players simultaneously

* **Human vs Bot Differentiation**
  Clearly distinguish between real players and bots

* **Event Markers**
  Identify key gameplay events:

  * Kills
  * Deaths
  * Loot pickups
  * Storm deaths

* **Interactive Filters**
  Filter data by:

  * Match
  * Event type

* **Timeline Playback**
  Scrub through a match to observe how gameplay unfolds over time

* **Heatmap Overlay**
  Identify high-density zones such as:

  * Combat hotspots
  * High-traffic areas

---

## Design Choice: Focus on a Single Map

Instead of building shallow support for multiple maps, this tool focuses on **Ambrose Valley** to:

* Ensure precise coordinate mapping
* Maintain visual accuracy of overlays
* Enable deeper insights into player behavior
* Avoid inconsistencies across different map scales

This approach prioritizes **depth, accuracy, and usability** over breadth.

---

## Use Cases

* Analyze level design effectiveness
* Identify choke points and engagement zones
* Understand player movement patterns
* Improve map balance and gameplay flow

---

## Live Demo

👉 https://lila-match-explorer-nairthejus.streamlit.app

---

## Tech Stack

* Python
* Streamlit
* Plotly
* Pandas

---

## How to Run Locally

```bash
pip install -r requirements.txt
streamlit run app.py
```

---

## Notes

* Focused on clarity, usability, and actionable insights
* Designed with a level-design and gameplay analysis perspective

---

## Author

Thejus Nair
