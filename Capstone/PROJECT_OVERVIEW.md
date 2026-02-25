# Order-to-Cash (O2C) Evidence Collector Agent

## 1. Functional Requirements

The Evidence Collector Agent is an intelligent autonomous system designed to streamline the complaint resolution process within the Order-to-Cash cycle. Its primary function is to automate the gathering of supporting evidence for incoming customer complaints.

*   **Input Processing**:
    *   Accept structured **Complaint Data** (e.g., Complaint ID, Category, routing info).
    *   Accept **Customer Profile** data (e.g., Account ID, Name, Address).
*   **Validation**:
    *   Perform strict cross-verification between the Complaint and Customer Profile to ensure the Customer ID (`KUNNR`) matches before processing.
    *   Reject invalid or mismatched inputs immediately without invoking backend tools.
*   **Data Aggregation (Evidence Gathering)**:
    *   Autonomously query simulated ERP systems to fetch:
        *   **Sales Orders** (VBAK/VBAP).
        *   **Deliveries** (LIKP/LIPS).
        *   **Billing Documents** (VBRK/VBRP).
    *   Dynamically identify linked entities (e.g., finding a Delivery ID from an Order) to deeper query **Warehouse Logs**.
*   **Analysis & Output**:
    *   Correlate timestamps and statuses across documents to detect anomalies (e.g., "Picked" vs. "Shipped" delays).
    *   Generate a consolidated **Evidence Packet (JSON)** containing all raw data plus a finding summary.

## 2. Technology Stack

*   **Artificial Intelligence**:
    *   **Framework**: **Microsoft AntoGen (v0.4+)** - Orchestrates the agent's reasoning, tool use, and conversation flow.
    *   **LLM Provider**: **Azure OpenAI Service** - Provides the underlying intelligence using the **GPT-4o** model for context understanding and decision making.
*   **Backend Application**:
    *   **Language**: **Python 3.10+**.
    *   **Web Framework**: **Flask** - Exposes the agent functionality via a RESTful API (`/run_agent`) to decouple the AI logic from the frontend.
    *   **Environment Management**: `python-dotenv` for secure credential storage.
*   **Frontend Interface**:
    *   **Structure**: HTML5 / JavaScript (Fetch API).
    *   **Styling**: **Bootstrap 5** for a responsive, clean user interface.
*   **Data Layer**:
    *   **Storage**: Simulated JSON-based file storage representing disparate system modules (SAP SD, Warehouse Management).

## 3. Solution Architecture

The solution follows a layered architecture designed for modularity and scalability:

1.  **Presentation Layer (Client)**
    *   A web-based UI accepts JSON file uploads for Complaints and Profiles.
    *   It communicates asynchronously with the backend via HTTP POST requests.

2.  **Application Layer (Flask Server)**
    *   Acts as the gateway. It receives the request, parses the JSON, and invokes the AI orchestration process.
    *   Handles errors and formats the final response for the client.

3.  **Intelligence Layer (AutoGen Agent)**
    *   **Persona**: "Evidence Collector Agent" with specific system instructions.
    *   **Tool Registry**: Contains the Python functions (`fetch_sales_orders`, etc.) that act as the agent's "hands."
    *   **Execution Loop**:
        1.  **Plan**: Agent analyzes input and decides which tool to call.
        2.  **Act**: Agent invokes the tool (e.g., `fetch_deliveries`).
        3.  **Observe**: Agent receives data (or empty results) and refutes the plan if necessary.
        4.  **Synthesize**: Agent compiles all findings into the final JSON structure.

4.  **Infrastructure Layer**
    *   **Azure OpenAI**: Processes the prompt and returns the next action or final text.
    *   **File System**: Acts as the mock database for ERP records.

### Architecture Diagram (Text Representation)

```mermaid
graph TD
    User[User / Frontend] -->|POST JSON| Flask[Flask API]
    Flask -->|Invoke| Agent[AutoGen Assistant Agent]
    
    subgraph "Intelligence Loop"
    Agent <-->|Reasoning| LLM[Azure OpenAI GPT-4o]
    Agent -->|Validation| Val[Input Validator]
    Agent <-->|Tool Call| Tools[Tool Registry]
    end
    
    subgraph "Data Sources (Simulated)"
    Tools -->|Read| SO[Sales Orders]
    Tools -->|Read| Del[Deliveries]
    Tools -->|Read| Bill[Billing Docs]
    Tools -->|Read| Logs[Warehouse Logs]
    end
    
    Agent -->|Return| Evidence[Evidence Packet JSON]
```
