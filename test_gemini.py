from config import llm

print("Sending request to Gemini...")

try:
    response = llm.invoke("Say only: Hello")

    print("SUCCESS")
    print(response)

except Exception as e:
    print("FAILED")
    print(type(e))
    print(e)