def assemble_order_lines(entities):
    order_lines = []

    current = {
        "quantity_text": None,
        "item_text": None,
        "service_text": None
    }

    field_map = {
        "QUANTITY": "quantity_text",
        "ITEM": "item_text",
        "SERVICE": "service_text"
    }

    for entity in entities:
        entity_type = entity["type"]

        if entity_type not in field_map:
            continue

        field = field_map[entity_type]
        text = entity["text"]

        # If the same type appears again before the
        # current line is finished, treat it as a new line.
        if current[field] is not None:

            if all(current.values()):
                order_lines.append(current)

            current = {
                "quantity_text": None,
                "item_text": None,
                "service_text": None
            }

        current[field] = text

        # As soon as quantity + item + service are available,
        # the order line is complete.
        if all(current.values()):
            order_lines.append(current)

            current = {
                "quantity_text": None,
                "item_text": None,
                "service_text": None
            }

    return order_lines