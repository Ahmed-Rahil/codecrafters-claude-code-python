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


    # Missing API key Error
    if not API_KEY:
        raise RuntimeError("OPENROUTER_API_KEY is not set")


    # OPENAI CLIENT init
    client = OpenAI(api_key=API_KEY, base_url=BASE_URL)
    
    # Message history array
    messages = [{"role": "user", "content": args.p}]

    #tools array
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
        },
        {
    "type": "function",
    "function": {
        "name": "Write",
        "description": "Write content to a file",
        "parameters": {
        "type": "object",
        "required": ["file_path", "content"],
        "properties": {
            "file_path": {
            "type": "string",
            "description": "The path of the file to write to"
            },
            "content": {
            "type": "string",
            "description": "The content to write to the file"
            }
        }
        }
    }
    }
    ]

    while True:
        #CHAT INIT
        chat = client.chat.completions.create(
            model="anthropic/claude-haiku-4.5",
            messages = messages,
            tools = tools
        )

        #response from llm api call 
        message = chat.choices[0].message

        # Response Parsing
        if not chat.choices or len(chat.choices) == 0:
            raise RuntimeError("no choices in response")
        
        elif not message.tool_calls:
            
            print(message.content)
            break
        
        assistant_content = []
        if message.content:
            assistant_content.append({
                "type": "text",
                "text": message.content,
            })

        for tool_call in message.tool_calls:
            assistant_content.append({
                "type": "tool_use",
                "id": tool_call.id,
                "name": tool_call.function.name,
                "input": json.loads(tool_call.function.arguments),
            })

        messages.append({
                "role": "assistant",
                "content": assistant_content,
            })

        tool_results = []

        for tool_call in message.tool_calls:
            if tool_call.function.name == "Read":
                args = json.loads(tool_call.function.arguments)
                with open(args["file_path"], "r", encoding="utf-8") as file:
                    content = file.read()

                tool_results.append({
                    "type": "tool_result",
                    "tool_use_id": tool_call.id,
                    "content": [
                        {
                            "type": "text",
                            "text": content,
                        }
                    ],
                })

            elif tool_call.function.name == "Write":
                args = json.loads(tool_call.function.arguments)
                with open(args["file_path"], "w", encoding="utf-8") as file:
                    file.write(args["content"])

                tool_results.append({
                    "type": "tool_result",
                    "tool_use_id": tool_call.id,
                    "content": [
                        {
                            "type": "text",
                            "text": "written",
                        }
                    ],
                })

        if tool_results:
            messages.append({
                "role": "user",
                "content": tool_results + [
                    {
                        "type": "text",
                        "text": "continue",
                    }
                ],
            })
        # You can use print statements as follows for debugging, they'll be visible when running tests.
        print("Logs from your program will appear here!", file=sys.stderr)
        # print(f"\n\n prompt given to llm is : \n {messages} + {tools}" )
        # if not chat.choices or len(chat.choices) == 0:
        #     print("response from llm : ", chat.choices[0].message.content) # give None when tool call
        #     print(f"\n\n complete message history : {messages}")

        #print(chat.choices[0].message.tool_calls[0].function.name)

    # TODO: Uncomment the following line to pass the first stage
    # print(chat.choices[0].message.content)
    # print(chat.choices[0].message.tool_calls[0].function.name)
    


if __name__ == "__main__":
    main()
