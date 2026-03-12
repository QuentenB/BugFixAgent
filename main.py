import os
from dotenv import load_dotenv
from google import genai
from google.genai import types
import argparse
from prompts import system_prompt
from call_functions import available_functions, call_function

load_dotenv()
api_key = os.environ.get("GEMINI_API_KEY")

if api_key == None:
    raise RuntimeError("No API key")

client = genai.Client(api_key=api_key)

def main():
    parser = argparse.ArgumentParser(description="Chatbot")
    parser.add_argument("usr_prompt", type=str, help="User prompt")
    parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
    args = parser.parse_args()

    messages = [types.Content(role="user", parts=[types.Part(text=args.usr_prompt)])]
    for _ in range(20):
        response = client.models.generate_content(model="gemini-2.5-flash", contents=messages, config=types.GenerateContentConfig(tools=[available_functions], system_instruction=system_prompt))
        if response.usage_metadata == None:
            raise RuntimeError("Failed API request")
        
        if response.candidates:
            for candidate in response.candidates:
                messages.append(candidate.content)

        if args.verbose == True:
            print(f"User prompt: {args.usr_prompt}")
            print(f"Prompt tokens: {response.usage_metadata.prompt_token_count}")
            print(f"Response tokens: {response.usage_metadata.candidates_token_count}")


        function_results = []

        if response.function_calls != None:
            for function in response.function_calls:
                function_call_result = call_function(function, verbose=args.verbose)
                if not function_call_result.parts:
                    raise Exception("Error: no parts in result")
                if function_call_result.parts[0].function_response == None:
                    raise Exception("Error: No response")
                if function_call_result.parts[0].function_response.response == None:
                    raise Exception("Error: No response")
                
                function_results.append(function_call_result.parts[0])
                if args.verbose:
                    print(f"-> {function_call_result.parts[0].function_response.response}")
        else:
            print(response.text)
            return
    
        messages.append(types.Content(role="user", parts=function_results))

    print("Iteration limit reached")
    exit(1)
if __name__ == "__main__":
    main()
