"""UnimeType Transliteration 2.0 (v2.6) reference protocol & local client."""

from .protocol import (
    NO_ALTERNATIVE_SENTINEL,
    PROTOCOL_VERSION,
    SHORT_PROTOCOL_LANGUAGES,
    ConversionResult,
    LexiconEntry,
    LocalTranslitClient,
    build_raw_chatml_prompt,
    build_short_protocol_message,
    clean_model_output,
    matches_short_protocol_model,
    normalize_language,
)

__version__ = "2.6.0"

__all__ = [
    "__version__",
    "NO_ALTERNATIVE_SENTINEL",
    "PROTOCOL_VERSION",
    "SHORT_PROTOCOL_LANGUAGES",
    "ConversionResult",
    "LexiconEntry",
    "LocalTranslitClient",
    "build_raw_chatml_prompt",
    "build_short_protocol_message",
    "clean_model_output",
    "matches_short_protocol_model",
    "normalize_language",
]
