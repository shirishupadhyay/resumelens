from app.services.llm_service import llm_service

response = llm_service.generate(
    "Explain what Retrieval Augmented Generation is in 3 sentences."
)

print("\nLLM RESPONSE:")
print(response)
