# Quest 1: First Tool-Using AI

A simple Python script demonstrating how an AI model can call a local function (`get_product_price`) to look up product prices from `products.json`.

## Files
- `main.py` — Runs the tool-use loop using the OpenAI Python SDK.
- `products.json` — Local product catalog storing item names and prices.

## How the Tool-Use Loop Works
1. **Prompt + Tool Definition:** The script sends the user's question along with the JSON schema of the available tool (`get_product_price`) to the model.
2. **Model Decision:** The model realizes it doesn't know the local price and responds with a structured `tool_call` containing the function name and arguments (e.g., `{"product_name": "keyboard"}`).
3. **Local Execution:** The script intercepts the `tool_call`, runs the actual Python function `get_product_price()`, and reads the value from `products.json`.
4. **Return Tool Output:** The script appends the function's output to the conversation history with `role: "tool"` and the matching `tool_call_id`.
5. **Final Response:** The model receives the updated conversation, reads the tool's output, and generates a natural-language answer for the user.

## How to Run
```bash
pip install openai
export OPENAI_API_KEY="your-api-key-here"
python main.py
