from dotenv import load_dotenv
load_dotenv()  # Load environment variables from .env file

MAX_INTERNAL_QUERIES = 4
MAX_WEB_QUERIES = 4
MAX_RETRIEVAL_ROUNDS = 2

MAX_EVIDENCE_TOKENS = 2500
MAX_HISTORY_TOKENS = 800
MAX_OUTPUT_TOKENS = 1024

RERANK_TOP_K = 3