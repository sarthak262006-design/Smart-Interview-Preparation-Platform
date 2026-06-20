AQ.Ab8RN6Iv4uipTImFQ7MHIyhkdFraNug44fqlo3U_JdSu4eta5g

import google.generativeai as genai

genai.configure(api_key="AQ.Ab8RN6Iv4uipTImFQ7MHIyhkdFraNug44fqlo3U_JdSu4eta5g")

model = genai.GenerativeModel("gemini-2.5-flash")

response = model.generate_content(
    "Generate 5 Python interview questions for freshers"
)

print(response.text)