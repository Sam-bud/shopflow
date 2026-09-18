from urllib.parse import quote


def build_whatsapp_message(
    business_name: str,
    branch_name: str,
    items: list,
    total: float,
    currency: str
):
    lines = []

    lines.append(business_name)
    lines.append(f"Branch: {branch_name}")
    lines.append("")
    lines.append("Order Details:")

    for item in items:
        lines.append(
            f'{item["quantity"]} x {item["item_name"]} - '
            f'{item["service_name"]} = '
            f'{currency} {item["line_total"]}'
        )

    lines.append("")
    lines.append(f"Total: {currency} {total}")

    return "\n".join(lines)


def build_whatsapp_url(number: str, message: str):
    encoded_message = quote(message)
    return f"https://wa.me/{number}?text={encoded_message}"