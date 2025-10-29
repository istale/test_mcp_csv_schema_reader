# MCP Server Development Protocol (Offline Python Edition)

⚠️ **CRITICAL RULE:**  
**DO NOT USE `attempt_completion` BEFORE TESTING.**  
Offline development must guarantee full functionality before integration.

---

## Step 1: Planning (PLAN MODE)

### Define the Purpose
- What specific problem does this **offline MCP tool** solve?
- What **local resources** or **system commands** will it interact with?
  - e.g., file I/O, CSV parsing, database access, local hardware APIs.

### Authentication / Environment
- Offline tools typically rely on **local configuration**:
  - □ No network authentication  
  - □ Local token or configuration file (e.g., `config.yaml`)  
  - □ System environment variables  

---

## Step 2: Implementation (ACT MODE)

### 1. Bootstrap

Install the MCP SDK for **Python-only, offline environments**:

```bash
# Standard installation
pip install mcp
```

Offline MCP environments should:
- Not rely on external APIs.
- Use **local data or simulated endpoints**.
- Be reproducible using a `requirements.txt` file for dependency tracking.

---

### 2. Core Implementation

All tools must:

- Use the **MCP Python SDK**
- Implement **detailed logging**
- Include **type hints** and **structured docstrings**
- Handle **errors gracefully** with contextual logs

Example logging pattern:

```python
# file: my_offline_mcp_server.py
import logging

logging.basicConfig(
    level=logging.INFO,
    format='[%(levelname)s] %(asctime)s - %(message)s',
)

def example_tool(input_path: str) -> dict:
    """
    Example offline tool.
    Reads a local CSV and returns metadata summary.

    Args:
        input_path (str): Path to local CSV file

    Returns:
        dict: Summary of file content (columns, row count, etc.)
    """
    logging.info("[Setup] Initializing offline tool...")
    try:
        logging.info(f"[FileIO] Reading local file: {input_path}")
        with open(input_path, "r") as f:
            lines = f.readlines()
        return {"line_count": len(lines), "preview": lines[:5]}
    except Exception as e:
        logging.error(f"[Error] Failed to process file: {e}")
        raise
```

---

### 3. Configuration

Add the server definition to your **local MCP settings**.

```bash
# Register the offline MCP server manually
mcp install my_offline_mcp_server.py
```

or in `.mcp/settings.json`:

```json
{
  "mcpServers": {
    "offline-csv-reader": {
      "command": "python",
      "args": ["my_offline_mcp_server.py"],
      "env": {
        "DATA_PATH": "/mnt/data"
      },
      "disabled": false,
      "autoApprove": []
    }
  }
}
```

✅ Use **absolute paths** to ensure offline reproducibility.  
✅ Avoid network calls or dependencies on online services.

---

## Step 3: Testing (BLOCKER ⛔️)

### Pre-Completion Testing Checklist

Before using `attempt_completion`, verify the following for **every tool**:

- [ ] Each function tested with **valid offline inputs**
- [ ] **Output format** confirmed correct (dict, list, etc.)
- [ ] Error handling tested with invalid or missing files
- [ ] All logs printed clearly in terminal

**Do not proceed** until **all tests pass.**

Example testing command:

```bash
python my_offline_mcp_server.py --test
```

---

## Step 4: Completion

### Final Verification Checklist

- [ ] All tools tested with multiple valid inputs  
- [ ] Output verified and documented  
- [ ] No online dependencies  
- [ ] Proper error handling and logging verified  

Only after all above checks are confirmed ✅, you may execute:

```
attempt_completion
```

---

## Key Offline Requirements

- ✓ Must use **MCP SDK (Python)**
- ✓ Must have **comprehensive local logging**
- ✓ Must function **without internet access**
- ✓ Must handle **file-based and system-level errors gracefully**
- ⛔ Never skip testing before completion
- ⛔ Never depend on online endpoints or API keys

---

**Summary:**  
This offline-focused MCP protocol ensures your Python-based tools are fully local, reproducible, and validated before integration. It replaces all network/API logic with deterministic offline workflows while maintaining the original MCP testing discipline.
