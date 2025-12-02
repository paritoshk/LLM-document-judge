"""Data types and models for submittal extraction"""

import json
from enum import Enum
from typing import List, Optional
from pydantic import BaseModel, Field, model_validator


class Product(BaseModel):
    """Represents a single product variant extracted from a document.

    This Pydantic model provides a structured representation of a product,
    including its name, identifier, family, and manufacturer.

    Attributes:
        product_name (str): The common, human-readable name of the product.
        variant_identifier (str): The specific model number, type, or other
                                  key feature that distinguishes this variant.
        product_family (str): The broader family or category the product belongs to.
        manufacturer (str): The name of the company that manufactures the product.
    """
    product_name: str = Field(description="Human-readable product name")
    variant_identifier: str = Field(description="Key distinguishing feature")
    product_family: str = Field(description="Product family name")
    manufacturer: str = Field(description="Manufacturer name")


class AnnotationType(str, Enum):
    """Enumeration for the types of visual annotations found in a document.

    This Enum standardizes the classification of visual markers like highlights,
    boxes, or circles that are used to select products.

    Attributes:
        HIGHLIGHT (str): A highlight marking.
        BOX (str): A drawn box or rectangle.
        CIRCLE (str): A drawn circle or oval.
        NONE (str): No annotation was found.
        UNKNOWN (str): The annotation type could not be determined.
    """
    HIGHLIGHT = "highlight"
    BOX = "box"
    CIRCLE = "circle"
    NONE = "none"
    UNKNOWN = "unknown"


class ExtractionResult(BaseModel):
    """Represents the final, consolidated result of an extraction process.

    This model holds the list of extracted products, along with metadata such as
    a confidence score, the type of annotation found, and the relevant page numbers.

    Attributes:
        products (List[Product]): A list of the `Product` objects that were extracted.
        confidence_score (Optional[float]): A score from 0.0 to 1.0 indicating the
                                             model's confidence in the result.
        annotation_type (AnnotationType): The primary type of annotation detected.
        page_numbers (List[int]): A sorted list of unique page numbers where the
                                  products were found.
    """
    products: List[Product] = Field(default_factory=list)
    confidence_score: Optional[float] = None
    annotation_type: AnnotationType = AnnotationType.UNKNOWN
    page_numbers: List[int] = Field(default_factory=list)

    @model_validator(mode="after")
    def _compute_defaults(cls, values):
        conf = values.confidence_score or (0.7 if values.products else 0.0)
        values.confidence_score = min(1.0, max(0.0, conf))
        try:
            values.page_numbers = sorted({int(p) for p in values.page_numbers})
        except:
            values.page_numbers = []
        return values


def _product_schema_block() -> str:
    """Generates a JSON schema string for use in language model prompts.

    This schema defines the expected structure for product extraction, guiding the
    language model to produce consistent, parsable JSON. It specifies the format
    for products, confidence scores, and other metadata.

    Returns:
        str: A JSON string representing the product data schema.
    """
    schema = {
        "type": "object",
        "properties": {
            "products": {
                "type": "array",
                "items": {
                    "type": "object",
                    "properties": {
                        "product_name": {"type": "string"},
                        "variant_identifier": {"type": "string"},
                        "product_family": {"type": "string"},
                        "manufacturer": {"type": "string"},
                    },
                    "required": ["product_name", "variant_identifier", "product_family", "manufacturer"],
                },
            },
            "confidence_score": {"type": "number", "minimum": 0, "maximum": 1},
            "annotation_type": {"type": "string", "enum": ["highlight", "box", "circle", "none", "unknown"]},
            "page_numbers": {"type": "array", "items": {"type": "integer"}},
        },
        "required": ["products"],
    }
    return json.dumps(schema, ensure_ascii=False)