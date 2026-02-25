# Evidence Collector Agent

This project implements an "Evidence Collector Agent" using AutoGen (v0.4+) and Flask.

## Structure

- `agents/evidence_collector.py`: The AutoGen agent logic.
- `app.py`: The Flask web application.
- `templates/index.html`: The frontend UI.
- `Data Source/`: Simulated ERP/CRM data files.
- `Input/`: Sample complaint input.
- `Output/`: Sample output location (agent generates output dynamically).

## Setup & Run

1. Ensure Python 3.10+ (tested on 3.13) is installed.
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Run the Flask application:
   ```bash
   python app.py
   ```
4. Open your browser at `http://localhost:5000`.

## Features

- **Agentic AI**: Uses `AnswerAgent` from AutoGen to intelligently query data sources.
- **Tools**: The agent has access to simulated tools for Sales Orders, Deliveries, Billing, and Warehouse Logs.
- **Dynamic Aggregation**: The agent follows the O2C logic to link Customer -> Order -> Delivery -> Logs.
