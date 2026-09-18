LABEL_TO_ID = {
    "O": 0,
    "B-QUANTITY": 1,
    "B-ITEM": 2,
    "I-ITEM": 3,
    "B-SERVICE": 4,
    "I-SERVICE": 5
}

ID_TO_LABEL = {
    value: key
    for key, value in LABEL_TO_ID.items()
}