
from ai_service import analyze_ticket


result = analyze_ticket(
    title="Laptop Wi-Fi Issue",
    description=(
        "My laptop connects to office Wi-Fi, "
        "but I cannot access the internet. "
        "Restarting the laptop did not solve the issue."
    )
)

print("\n========== GEMINI AI RESULT ==========")

print("Category:", result.category)

print("Suggested Priority:", result.suggested_priority)

print("Recommendation:", result.recommendation)

print("Confidence:", result.confidence)

print("======================================")
