"""Global constants — never change EMBEDDING_MODEL after first ingest."""

EMBEDDING_MODEL = "text-embedding-3-small"
EMBEDDING_DIMS = 1536

CHROMA_COLLECTION = "weather_news"

GROUNDEDNESS_THRESHOLD = 0.85
MAX_REVISION_CYCLES = 2

PRISM_VERSION = "1.0.0"
PRISM_NAME = "PRISM"
PRISM_FULL_NAME = "Persistent Retrieval & Intelligence Synthesis Machine"

LOCATIONS = [
    "Mumbai", "Bangalore", "Delhi", "Hyderabad",
    "Chennai", "Pune", "Kolkata", "New York", "London", "Singapore",
]

DEPARTMENTS = [
    "Engineering", "Product", "Design", "Marketing",
    "Finance", "Operations", "HR", "Sales",
]
