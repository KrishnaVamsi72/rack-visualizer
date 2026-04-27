# 🧬 Rack Visualizer

A **Streamlit** web app to enter a rack number, visualize the 72-slot physical layout, and simulate barcode scanning — with real-time stats, error logging, and sample details.

![Rack Visualizer](https://img.shields.io/badge/Streamlit-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)
![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=for-the-badge&logo=python&logoColor=white)

## Features

- 🔢 **Enter any rack number** — supports `SN-` and `XAUS-` rack prefixes
- 🟦 **72-slot grid visualizer** — color-coded by sample type and scan status
- 📡 **Manual scan** — scan one slot at a time
- ▶️ **Auto-scan** — fill all remaining slots automatically
- ⚠️ **Force error** — simulate a bad barcode scan
- 📊 **Live stats** — progress bars, counters, error log, and sample detail table
- 🔄 **Reset** — clear and restart with a new rack at any time

## Run Locally

**Prerequisites:** Python 3.10+

```bash
# 1. Clone the repo
git clone https://github.com/<your-username>/rack-visualizer.git
cd rack-visualizer

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run the app
streamlit run app.py
```

Open **http://localhost:8501** in your browser.

## Usage

1. Enter a rack number in the sidebar (e.g. `SN-RACK-001` or `XAUS-RACK-042`)
2. Use **Manual Scan** to scan one slot at a time
3. Use **Auto-Scan All Slots** to fill the entire rack
4. Use **Force Error** to simulate a barcode read failure
5. Expand **Scanned Sample Details** at the bottom to see all samples in a table
