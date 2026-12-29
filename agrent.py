import json
import os
from openai import OpenAI

client = OpenAI(api_key=os.environ["OPENAI_API_KEY"])

# 1. Define the local function (tool)
def get_product_price(product_name: str) -> str:
    with open("products.json", "r") as f:
        products = json.load(f)

    name = product_name.lower().strip()
    if name in products:
        return json.dumps({"product": name, "price_inr": products[name]})
    return json.dumps({"error": f"Product '{product_name}' not found."})

# 2. Describe the tool schema so the model knows when and how to call it
tools = [
    {
        "type": "function",
        "function": {
            "name": "get_product_price",
            "description": "Look up the price of a product in the local catalog (products.json).",
            "parameters": {
                "type": "object",
                "properties": {
                    "product_name": {
                        "type": "string",
                        "description": "The name of the product, e.g., laptop, monitor."
                    }
                },
                "required": ["product_name"]
            }
        }
    }
]

def run_agent(user_prompt: str):
    messages = [{"role": "user", "content": user_prompt}]

    # Step 1: Send the prompt and tool definitions to the model
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=messages,
        tools=tools,
        tool_choice="auto"
    )
    message = response.choices[0].message

    # Step 2: Check if the model decided to call a tool
    if message.tool_calls:
        messages.append(message)  # Add the model's tool-call request to history

        for tool_call in message.tool_calls:
            if tool_call.function.name == "get_product_price":
                args = json.loads(tool_call.function.arguments)
                print(f"[Tool Call] get_product_price({args})")

                # Step 3: Execute the local Python function
                result = get_product_price(args["product_name"])
                print(f"[Tool Result] {result}")

                # Step 4: Send the tool output back to the model
                messages.append({
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "content": result
                })

        # Step 5: Ask the model to generate the final answer using the tool result
        final_response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=messages
        )
        return final_response.choices[0].message.content

    return message.content

if __name__ == "__main__":
    prompt = input("Ask about a product price: ")
    print("\nAI:", run_agent(prompt))