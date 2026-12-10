def extract_entities(tokens, labels):
    entities = []

    current_label = None
    current_tokens = []

    def save_current():
        nonlocal current_label, current_tokens

        if current_label is not None and current_tokens:
            entities.append({
                "type": current_label,
                "text": " ".join(current_tokens)
            })

        current_label = None
        current_tokens = []

    for token, label in zip(tokens, labels):

        if label == "O":
            save_current()
            continue

        if label.startswith("B-"):
            save_current()

            current_label = label[2:]
            current_tokens = [token]

        elif label.startswith("I-"):
            entity_type = label[2:]

            if current_label == entity_type:
                current_tokens.append(token)
            else:
                # Invalid I- without corresponding B-
                # Start a new entity defensively
                save_current()
                current_label = entity_type
                current_tokens = [token]

    save_current()

    return entities