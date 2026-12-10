def token_features(
    tokens,
    index,
    rag_item_score=0.0,
    rag_service_score=0.0,
    rag_forward_item_score=0.0,
    rag_forward_service_score=0.0,
    rag_backward_item_score=0.0,
    rag_backward_service_score=0.0
):
    token = tokens[index]

    features = {
        "word.lower": token.lower(),
        "word.isdigit": token.isdigit(),
        "word.prefix2": token[:2].lower(),
        "word.suffix2": token[-2:].lower(),
        "position": index,
        "is_first": index == 0,
        "is_last": index == len(tokens) - 1,
        "rag.item_score": rag_item_score,
        "rag.service_score": rag_service_score,
        "rag.forward.item_score": rag_forward_item_score,
        "rag.forward.service_score": rag_forward_service_score,
        "rag.backward.item_score": rag_backward_item_score,
        "rag.backward.service_score": rag_backward_service_score    
    }

    if index > 0:
        previous_token = tokens[index - 1]

        features["prev.word.lower"] = previous_token.lower()
        features["prev.word.isdigit"] = previous_token.isdigit()
    else:
        features["BOS"] = True

    if index < len(tokens) - 1:
        next_token = tokens[index + 1]

        features["next.word.lower"] = next_token.lower()
        features["next.word.isdigit"] = next_token.isdigit()
    else:
        features["EOS"] = True

    return features