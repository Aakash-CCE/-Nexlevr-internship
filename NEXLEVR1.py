import json
import os
from openai import OpenAI

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# 1. The local tool function
def get_product_price(product_name: str) -> str:
    """Look up a product's price in the local products.json file."""
    with open("products.json", "r") as f:
        products = json.load(f)

    key = product_name.strip().lower()
    if key in products:
        return json.dumps({"product": key, "price_inr": products[key]})
    return json.dumps({"error": f"Product '{product_name}' not found."})

# 2. Tool schema given to the model
tools = [
    {
        "type": "function",
        "function": {
            "name": "get_product_price",
            "description": "Look up the price of a product from the local catalog.",
            "parameters": {
                "type": "object",
                "properties": {
                    "product_name": {
                        "type": "string",
                        "description": "The name of the product, e.g., laptop or mouse.",
                    }
                },
                "required": ["product_name"],
            },
        },
    }
]

def run_agent(user_prompt: str):
    messages = [{"role": "user", "content": user_prompt}]

    # Step 1: Send prompt + tool definition to the model
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=messages,
        tools=tools,
        tool_choice="auto",
    )

    message = response.choices[0].message
    messages.append(message)

    # Step 2: Check if the model decided to call a tool
    if message.tool_calls:
        for tool_call in message.tool_calls:
            if tool_call.function.name == "get_product_price":
                args = json.loads(tool_call.function.arguments)
                print(f"[Tool Call] get_product_price({args})")

                # Step 3: Execute the local function
                result = get_product_price(**args)
                print(f"[Tool Result] {result}")

                # Step 4: Send the tool output back to the model
                messages.append(
                    {
                        "role": "tool",
                        "tool_call_id": tool_call.id,
                        "content": result,
                    }
                )

        # Step 5: Get the model's final answer using the tool result
        final_response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=messages,
        )
        print("
[Final Answer]")
        print(final_response.choices[0].message.content)
    else:
        print("
[Final Answer]")
        print(message.content)

if __name__ == "__main__":
    run_agent("How much does a mechanical keyboard or a regular keyboard cost?")
