from backend.ai.nlu.interpreter import interpret


BUSINESS_ID = "YK_LAUNDRY"


TEST_CASES = [

    # --------------------------------------------------
    # CLEAR ENGLISH
    # --------------------------------------------------

    {
        "name": "Clear English - wash shirts",
        "text": "wash 5 shirts",
        "expected_status": "SUCCESS",
        "expected_lines": [
            ("ITEM_SHIRT", "WASH", 5)
        ]
    },

    {
        "name": "Clear English - dry clean pants",
        "text": "please dry clean 2 pants",
        "expected_status": "SUCCESS",
        "expected_lines": [
            ("ITEM_TROUSER", "DRY_CLEAN", 2)
        ]
    },

    {
        "name": "Clear English - iron shirts",
        "text": "iron 3 shirts",
        "expected_status": "SUCCESS",
        "expected_lines": [
            ("ITEM_SHIRT", "IRON", 3)
        ]
    },

    {
        "name": "Clear English - blanket",
        "text": "wash 1 blanket",
        "expected_status": "SUCCESS",
        "expected_lines": [
            ("ITEM_BLANKET", "WASH", 1)
        ]
    },


    # --------------------------------------------------
    # ENGLISH VARIATIONS / IMPERFECT SPEECH
    # --------------------------------------------------

    {
        "name": "Quantity as word",
        "text": "wash five shirts",
        "expected_status": "SUCCESS",
        "expected_lines": [
            ("ITEM_SHIRT", "WASH", 5)
        ]
    },

    {
        "name": "Known item typo alias",
        "text": "wash five shrt",
        "expected_status": "SUCCESS",
        "expected_lines": [
            ("ITEM_SHIRT", "WASH", 5)
        ]
    },

    {
        "name": "Collapsed dryclean",
        "text": "dryclean 2 pants",
        "expected_status": "SUCCESS",
        "expected_lines": [
            ("ITEM_TROUSER", "DRY_CLEAN", 2)
        ]
    },

    {
        "name": "Different word order",
        "text": "2 pants dry clean",
        "expected_status": "SUCCESS",
        "expected_lines": [
            ("ITEM_TROUSER", "DRY_CLEAN", 2)
        ]
    },


    # --------------------------------------------------
    # HINGLISH
    # --------------------------------------------------

    {
        "name": "Hinglish wash",
        "text": "mujhe teen shirts wash karna hai",
        "expected_status": "SUCCESS",
        "expected_lines": [
            ("ITEM_SHIRT", "WASH", 3)
        ]
    },

    {
        "name": "Hinglish dry clean",
        "text": "do pants dry clean karo",
        "expected_status": "SUCCESS",
        "expected_lines": [
            ("ITEM_TROUSER", "DRY_CLEAN", 2)
        ]
    },

    {
        "name": "Hinglish short form",
        "text": "5 shirt wash karo",
        "expected_status": "SUCCESS",
        "expected_lines": [
            ("ITEM_SHIRT", "WASH", 5)
        ]
    },


    # --------------------------------------------------
    # SPEECH RECOGNITION PROBLEM
    # --------------------------------------------------

    {
        "name": "Ambiguous STT transcript",
        "text": "5 shirt do na",
        "expected_status": "CLARIFY",
        "expected_lines": []
    },

    {
        "name": "STT two becomes to",
        "text": "wash to shirts",
        "expected_status": "CLARIFY",
        "expected_lines": []
    },


    # --------------------------------------------------
    # HINDI / DEVANAGARI
    # These are desired behaviour.
    # They may fail now - that tells us what to improve.
    # --------------------------------------------------

    {
        "name": "Hindi Devanagari wash",
        "text": "तीन शर्ट वॉश",
        "expected_status": "SUCCESS",
        "expected_lines": [
            ("ITEM_SHIRT", "WASH", 3)
        ]
    },

    {
        "name": "Hindi Devanagari dry clean",
        "text": "दो पैंट ड्राई क्लीन",
        "expected_status": "SUCCESS",
        "expected_lines": [
            ("ITEM_TROUSER", "DRY_CLEAN", 2)
        ]
    },


    # --------------------------------------------------
    # INCOMPLETE ORDERS
    # --------------------------------------------------

    {
        "name": "Missing service",
        "text": "5 shirts",
        "expected_status": "CLARIFY",
        "expected_lines": []
    },

    {
        "name": "Missing quantity",
        "text": "dry clean pants",
        "expected_status": "CLARIFY",
        "expected_lines": []
    },

    {
        "name": "Only service",
        "text": "wash",
        "expected_status": "CLARIFY",
        "expected_lines": []
    },


    # --------------------------------------------------
    # INVALID BUSINESS COMBINATION
    # T-Shirt doesn't support DRY_CLEAN in catalog
    # --------------------------------------------------

    {
        "name": "Invalid catalog combination",
        "text": "dry clean 2 t-shirt",
        "expected_status": "CLARIFY",
        "expected_lines": []
    },


    # --------------------------------------------------
    # MULTIPLE ORDER LINES
    # --------------------------------------------------

    {
        "name": "Multiple items",
        "text": "wash 3 shirts and dry clean 2 pants",
        "expected_status": "SUCCESS",
        "expected_lines": [
            ("ITEM_SHIRT", "WASH", 3),
            ("ITEM_TROUSER", "DRY_CLEAN", 2)
        ]
    },
]


def get_status(result):

    order_lines = result.get(
        "order_lines",
        []
    )

    if not order_lines:
        return "CLARIFY"

    for line in order_lines:

        if not line.get("valid"):
            return "CLARIFY"

    return "SUCCESS"


def get_actual_lines(result):

    actual_lines = []

    for line in result.get(
        "order_lines",
        []
    ):

        if not line.get("valid"):
            continue

        actual_lines.append(
            (
                line.get("item_id"),
                line.get("service_id"),
                line.get("quantity")
            )
        )

    return actual_lines


passed = 0
failed = 0


for number, test_case in enumerate(
    TEST_CASES,
    start=1
):

    result = interpret(
        test_case["text"],
        BUSINESS_ID
    )

    actual_status = get_status(
        result
    )

    actual_lines = get_actual_lines(
        result
    )

    status_correct = (
        actual_status
        == test_case["expected_status"]
    )

    lines_correct = True

    if (
        test_case["expected_status"]
        == "SUCCESS"
    ):

        lines_correct = (
            actual_lines
            == test_case["expected_lines"]
        )

    success = (
        status_correct
        and lines_correct
    )


    print("\n" + "=" * 70)

    print(
        f"TEST {number}: "
        f"{test_case['name']}"
    )

    print(
        "INPUT:",
        test_case["text"]
    )

    print(
        "EXPECTED STATUS:",
        test_case["expected_status"]
    )

    print(
        "ACTUAL STATUS:",
        actual_status
    )

    if (
        test_case["expected_status"]
        == "SUCCESS"
    ):

        print(
            "EXPECTED:",
            test_case["expected_lines"]
        )

        print(
            "ACTUAL:",
            actual_lines
        )


    if success:

        print("RESULT: PASS")
        passed += 1

    else:

        print("RESULT: FAIL")

        print(
            "LABELS:",
            result.get("labels")
        )

        print(
            "ENTITIES:",
            result.get("entities")
        )

        print(
            "ORDER LINES:",
            result.get("order_lines")
        )

        failed += 1


print("\n" + "=" * 70)

print("TEST SUMMARY")

print("TOTAL :", len(TEST_CASES))
print("PASSED:", passed)
print("FAILED:", failed)

print("=" * 70)