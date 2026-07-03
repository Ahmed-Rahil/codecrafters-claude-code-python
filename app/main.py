import argparse
import os
import sys
import json

from openai import OpenAI

API_KEY = os.getenv("OPENROUTER_API_KEY")
BASE_URL = os.getenv("OPENROUTER_BASE_URL", default="https://openrouter.ai/api/v1")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("-p", required=True)
    args = p.parse_args()

    # Propmt
    

    # Missing API key Error
    if not API_KEY:
        raise RuntimeError("OPENROUTER_API_KEY is not set")


    # OPENAI CLIENT init
    client = OpenAI(api_key=API_KEY, base_url=BASE_URL)
    # tool_call_response = ""
    messages = [{"role": "user", "content": args.p}]
    tools_response =[]
    tools = [
                {
    "type": "function",
    "function": {
        "name": "Read",
        "description": "Read and return the contents of a file",
        "parameters": {
        "type": "object",
        "properties": {
            "file_path": {
            "type": "string",
            "description": "The path to the file to read"
            }
        },
        "required": ["file_path"]
        }
    }
    }
    ]

    while True:
        #CHAT INIT
        chat = client.chat.completions.create(
            model="anthropic/claude-haiku-4.5",
            messages = messages + tools
        )

        # Response Parsing
        if not chat.choices or len(chat.choices) == 0:
            raise RuntimeError("no choices in response")
        
        elif not chat.choices[0].message.tool_calls:
            messages.append({
                "role":"assistant",
                "content": chat.choices[0].message.content
            })
            print(chat.choices[0].message.content)
            exit

        else:
            for tool_call in chat.choices[0].message.tool_calls :
                tool = tool_call.function.name
                tool_call_id = tool_call.id

                if tool == "read" or "Read":
                    argument_file_path = json.loads(tool_call.function.arguments)

                    with open(argument_file_path["file_path"], "r", encoding="utf-8") as file:
                        content = file.read()
                        messages.append({
                            "role":"tool",
                            "tool_call_id" : tool_call_id,
                            "content" : content
                        })
                        print(content)



    # You can use print statements as follows for debugging, they'll be visible when running tests.
        print("Logs from your program will appear here!", file=sys.stderr)
        print(f"\n\n prompt given to llm is : \n {messages} + {tools}" )
        if not chat.choices or len(chat.choices) == 0:
            print("response from llm : ", chat.choices[0].message.content) # give None when tool call
            print(f"\n\n complete message history : {messages}")
            
        print(chat.choices[0].message.tool_calls[0].function.name)

    # TODO: Uncomment the following line to pass the first stage
    # print(chat.choices[0].message.content)
    # print(chat.choices[0].message.tool_calls[0].function.name)
    


if __name__ == "__main__":
    main()
