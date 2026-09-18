# ShopFlow AI Architecture

## Goal

Convert customer text or speech into a structured order using:

- Normalization
- Small NLU model
- RAG
- Business configuration
- Deterministic validation
- Pricing

---

## Runtime Flow

Customer text

    ↓

Tokenizer

    ↓

Feature Extraction

    ↓

DictVectorizer

    ↓

ORDER_NLU_V1
Logistic Regression

    ↓

Token Classification

    O
    B-QUANTITY
    B-ITEM
    I-ITEM
    B-SERVICE
    I-SERVICE

    ↓

Entity Assembly

    quantity
    item_text
    service_text

    ↓

RAG

    Resolve business-specific
    items and services

    ↓

Business Config

    Validate:
    - item
    - service
    - quantity
    - item/service combination

    Get:
    - current price
    - currency

    ↓

Order


## Model and RAG Configuration

Frontend sends:

- business_id
- branch_id
- text

The frontend does not select the AI model.

At application startup, backend configuration is loaded.

Example:

    YK_LAUNDRY
        business = LAUNDRY
        model_id = ORDER_NLU_V1
        rag_id = YK_LAUNDRY

    ABC_LAUNDRY
        business = LAUNDRY
        model_id = ORDER_NLU_V1
        rag_id = ABC_LAUNDRY

Multiple businesses may share the same model.

A business may later use a different model without changing frontend code.

## Responsibility Boundaries

### Model

Learns language structure:

- quantity expressions
- item expressions
- service expressions
- word order
- sentence patterns

### RAG

Provides business-specific knowledge:

- item vocabulary
- service vocabulary
- aliases
- synonyms
- semantic matching

### Business Config

Authoritative source for:

- prices
- quantity limits
- valid item/service combinations
- currency
- business rules

### Branch ID

Used only for the order transaction.

It is not used to choose the model or RAG knowledge.