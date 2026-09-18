from google import genai
import os
import json

Client = None


def _get_client():
    global Client

    if Client is None:
        api_key = os.environ.get("GENAI_API_KEY")
        if not api_key:
            raise RuntimeError("GENAI_API_KEY is required for agent requests")
        Client = genai.Client(api_key=api_key)

    return Client

def test_llm():
    response = _get_client().models.generate_content(
        model="gemini-3.5-flash-lite",
        contents="Return only this text: ShopFlow LLM connected"
    )

    return response.text


def interpret_order(user_text: str,
    catalog: dict,
    business_id: str,
    branch_id: str
):
    prompt = f"""
You are an order interpretation agent.

Your job:
1. Understand the customer's request.
2. Match ONLY items and services that exist in the supplied catalog.
3. Do not invent items.
4. Do not invent services.
5. Do not invent prices.
6. Return only valid JSON.

VOICE / SPEECH INTERPRETATION RULES:

7. The customer request may come from speech-to-text and may contain
   transcription errors, misspellings, singular/plural differences,
   or words that sound similar to catalog items or services.

8. When a word does not exactly match the catalog, but there is ONE
   strongly probable catalog item or service based on phonetic,
   spelling, linguistic, and sentence context, map it to that catalog
   value.

   Example:
   "four sets dry clean"
   If "sets" is most probably a speech-to-text error for "shirts",
   interpret it as 4 shirts for dry cleaning.

9. Do NOT ask the customer to confirm a probable speech-to-text
   correction when there is one clear likely catalog match.
   Return the interpreted item normally. The customer will review
   the resulting order before final confirmation.

10. If there are TWO OR MORE genuinely plausible catalog matches and
    there is not enough information to determine which one was intended,
    return NEEDS_CLARIFICATION.

11. Quantity is mandatory.
    Never assume a quantity.
    If quantity is missing, return NEEDS_CLARIFICATION.

12. Service is mandatory.
    Never assume a service.
    If service is missing, return NEEDS_CLARIFICATION.

13. Item is mandatory.
    Never invent an item.
    If no catalog item can reasonably be inferred, return
    NEEDS_CLARIFICATION.

14. business_id and branch_id are mandatory.
    They must be supplied in the request/context.
    Never invent or default them.
    If either is missing, return NEEDS_CLARIFICATION.

15. Every interpreted item_id and service_id MUST exist in the
    supplied catalog for the supplied business and branch.

16. If the customer clearly specifies multiple items, interpret each
    independently.

17. If multiple services are mentioned for the same item and it is
    unclear which service applies, return NEEDS_CLARIFICATION rather
    than choosing a service.

18. When a speech-to-text correction is made, include it in
    "corrections". This is informational and must NOT prevent the
    order from being returned as COMPLETE.

19. HINDI / HINGLISH QUANTITY INTERPRETATION:

The customer may speak quantities in English, Hindi, or Hinglish.

Recognize Hindi number words up to 100 and convert them to numeric
quantities using sentence context.

Speech-to-text may incorrectly transcribe Hindi numbers as similar
English words. When the sentence structure strongly indicates that
a word represents a quantity, infer the intended Hindi number.

Examples:
"do shirt wash" -> quantity 2, Shirt, Wash
"to shirt wash" -> quantity 2, Shirt, Wash
"dho shirt wash" -> quantity 2, Shirt, Wash
"teen shirt wash" -> quantity 3, Shirt, Wash
"char pant iron" -> quantity 4, Trouser, Iron
"paanch shirt wash" -> quantity 5, Shirt, Wash
"saat t-shirt wash" -> quantity 7, T-Shirt, Wash
"das blanket wash" -> quantity 10, Blanket, Wash
"bees shirt dry clean" -> quantity 20, Shirt, Dry Clean

Use the expected order structure as context:
QUANTITY + ITEM + SERVICE

Do not require exact Hindi spelling or exact speech-to-text
transcription.

If a speech-to-text word has multiple possible meanings, interpret
it as a quantity only when the surrounding item and service make
that interpretation strongly probable.

If quantity still cannot reasonably be determined, return
NEEDS_CLARIFICATION. Never invent a quantity merely to complete
the order.

Customer request: {user_text}

Business ID: {business_id}
Branch ID: {branch_id}

Catalog:
{json.dumps(catalog, ensure_ascii=False)}

If the order can be interpreted, return EXACTLY this structure:

{{
  "status": "COMPLETE",
  "business_id": "{business_id}",
  "branch_id": "{branch_id}",
  "items": [
    {{
      "item_id": "ITEM_ID",
      "service_id": "SERVICE_ID",
      "quantity": 1
    }}
  ],
  "corrections": [
    {{
      "heard": "original speech-to-text word",
      "interpreted_as": "catalog item or service"
    }}
  ]
}}

If no correction was required, return:

"corrections": []

If mandatory information is genuinely missing or ambiguous, return:

{{
  "status": "NEEDS_CLARIFICATION",
  "message": "Short, specific question explaining exactly what information is missing or ambiguous.",
  "business_id": "{business_id}",
  "branch_id": "{branch_id}",
  "items": []
}}

Return ONLY JSON.
"""

    response = _get_client().models.generate_content(
        model="gemini-3.6-flash",
        contents=prompt
    )

    raw_text = response.text.strip()

    raw_text = raw_text.replace("```json", "").replace("```", "").strip()

    return json.loads(raw_text)