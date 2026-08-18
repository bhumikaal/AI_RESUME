import google.generativeai as genai

genai.configure(api_key="AQ.Ab8RN6LicbBXUioZ4cT1MqbcFQ6e3gW5izS5MCppeyQWy2qXvg")

print("Available Models:\n")

for model in genai.list_models():
    print(model.name)
    