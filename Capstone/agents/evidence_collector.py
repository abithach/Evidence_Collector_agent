import json
import os
import asyncio
from typing import Dict, Any, List
from autogen_agentchat.agents import AssistantAgent
from autogen_agentchat.messages import TextMessage
from autogen_ext.models.openai import AzureOpenAIChatCompletionClient
from autogen_core import CancellationToken

DATA_SOURCE_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "Data Source")

def _read_json_file(filename: str) -> Dict[str, Any]:
    try:
        filepath = os.path.join(DATA_SOURCE_DIR, filename)
        with open(filepath, 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        return {}
    except Exception as e:
        return {"error": str(e)}

async def fetch_sales_orders(customer_id: str) -> List[Dict[str, Any]]:
    """Fetch sales orders for a given customer ID."""
    data = _read_json_file("sap_sales_order_vbak_vbap.json")
    if not data:
        return []
    if data.get("VBAK", {}).get("KUNNR") == customer_id:
        return [data]
    return []

async def fetch_deliveries(customer_id: str) -> List[Dict[str, Any]]:
    """Fetch deliveries for a given customer ID."""
    data = _read_json_file("sap_delivery_likp_lip.json")
    if not data:
        return []
    if data.get("LIKP", {}).get("KUNNR") == customer_id:
        return [data]
    return []

async def fetch_billing_docs(customer_id: str) -> List[Dict[str, Any]]:
    """Fetch billing documents for a given customer ID."""
    data = _read_json_file("sap_billing_vbrk_vbrp.json")
    if not data:
        return []
    if data.get("VBRK", {}).get("KUNNR") == customer_id:
        return [data]
    return []

async def fetch_warehouse_logs(delivery_id: str) -> List[Dict[str, Any]]:
    """Fetch warehouse logs for a given delivery ID."""
    data = _read_json_file("warehouse_log_sample_01.json")
    if not data:
        return []
    if data.get("delivery") == delivery_id:
        return [data]
    return []

async def _run_agent_async(complaint_json: Dict[str, Any], profile_json: Dict[str, Any]):
    model_client = AzureOpenAIChatCompletionClient(
        azure_deployment=os.getenv("AZURE_OPENAI_DEPLOYMENT", "gpt-4o"),
        model=os.getenv("AZURE_OPENAI_DEPLOYMENT", "gpt-4o"),
        api_version=os.getenv("AZURE_OPENAI_API_VERSION", "2025-01-01-preview"),
        azure_endpoint=os.getenv("AZURE_OPENAI_ENDPOINT"),
        api_key=os.getenv("AZURE_OPENAI_API_KEY"),
    )

    evidence_collector = AssistantAgent(
        name="Evidence_Collector_Agent",
        model_client=model_client,
        tools=[fetch_sales_orders, fetch_deliveries, fetch_billing_docs, fetch_warehouse_logs],
        max_tool_iterations=5,
        system_message="""You are an expert Evidence Collector Agent in an Order-to-Cash process. 
        Your goal is to gather all supporting data for a given complaint. 
        
        CRITICAL VALIDATION STEP:
        Before fetching any data, you MUST strictly validate the inputs:
        1. Complaint Validation: Check if 'complaint_id' and 'customer_id' exist.
        2. Customer Profile Validation: Check if 'KNA1' object and 'KUNNR' field exist.
        3. Cross-Reference: Verify that 'customer_id' in Complaint matches 'KUNNR' in Customer Profile.
        
        IF VALIDATION FAILS:
        Do NOT call any tools. Return this JSON structure immediately:
        {
            "status": "Invalid Input",
            "reason": "Detailed explanation of which validation rule failed (e.g. Mismatched Customer IDs: Complaint has X, Profile has Y)"
        }
        
        IF AND ONLY IF VALIDATION PASSES, proceed with the process:
        1. Fetch Sales Orders for this customer.
        2. Fetch Deliveries for this customer.
        3. Fetch Billing Documents for this customer.
        4. For each Delivery found, fetch the Warehouse Logs using the delivery ID (VBELN).
        5. Aggregate all this information into a single JSON structure called "Evidence Packet".
        6. Summarize the findings and detect any potential anomalies.
        7. Return the final Evidence Packet JSON.
        
        Output valid JSON only for the final result.
        """
    )

    complaint_str = json.dumps(complaint_json, indent=2)
    profile_str = json.dumps(profile_json, indent=2)
    
    message = f"""Please collect evidence for the following complaint.
    
Complaint Details:
{complaint_str}

Customer Profile:
{profile_str}

Produce the final evidence packet output."""
    
    # Run the agent
    result = await evidence_collector.run(task=message)
    
    # Extract messages
    history = []
    for msg in result.messages:
        content = ""
        if isinstance(msg, TextMessage):
            content = msg.content
        elif hasattr(msg, 'content'):
            content = str(msg.content)
            
        history.append({
            "role": msg.source,
            "content": content
        })
        
    return history

def run_evidence_collection_process(complaint_json: Dict[str, Any], profile_json: Dict[str, Any]):
    return asyncio.run(_run_agent_async(complaint_json, profile_json))
