"""Vendors brand logos from Simple Icons (CC0) into tools/icons.json.

Run once, or after adding a technology to TECH:  python tools/fetch_icons.py
"""
import json
import re
import urllib.request
from pathlib import Path

LATEST = "16.33.0"
LEGACY = "9.21.0"  # a few brands were removed from newer releases

# name: (simple-icons slug, version, brand hex)   or   name: (None, monogram, brand hex)
TECH = {
    "Python": ("python", LATEST, "3776AB"),
    "TypeScript": ("typescript", LATEST, "3178C6"),
    "JavaScript": ("javascript", LATEST, "F7DF1E"),
    "Java": ("openjdk", LATEST, "E76F00"),
    "C++": ("cplusplus", LATEST, "00599C"),
    "SQL": (None, "SQL", "336791"),
    "HTML": ("html5", LATEST, "E34F26"),
    "CSS": ("css", LATEST, "663399"),
    "Sass": ("sass", LATEST, "CC6699"),
    "Liquid": (None, "{%}", "7AB55C"),
    "Bash": ("gnubash", LATEST, "4EAA25"),
    "PowerShell": (None, "PS", "5391FE"),
    "React": ("react", LATEST, "61DAFB"),
    "Next.js": ("nextdotjs", LATEST, "000000"),
    "Vite": ("vite", LATEST, "9135FF"),
    "Tailwind CSS": ("tailwindcss", LATEST, "06B6D4"),
    "Three.js": ("threedotjs", LATEST, "000000"),
    "React Three Fiber": (None, "R3F", "000000"),
    "Motion": ("framer", LATEST, "0055FF"),
    "GSAP": ("gsap", LATEST, "0AE448"),
    "Radix UI": ("radixui", LATEST, "161618"),
    "Zustand": (None, "Zu", "443E38"),
    "TanStack Query": ("reactquery", LATEST, "FF4154"),
    "React Router": ("reactrouter", LATEST, "CA4245"),
    "Recharts": (None, "Rc", "22B5BF"),
    "Konva": ("konva", LATEST, "0D83CD"),
    "Mermaid": ("mermaid", LATEST, "FF3670"),
    "Bootstrap": ("bootstrap", LATEST, "7952B3"),
    "Electron": ("electron", LATEST, "47848F"),
    "PWA": ("pwa", LATEST, "5A0FC8"),
    "Node.js": ("nodedotjs", LATEST, "5FA04E"),
    "FastAPI": ("fastapi", LATEST, "009688"),
    "Fastify": ("fastify", LATEST, "000000"),
    "Spring Boot": ("springboot", LATEST, "6DB33F"),
    "Pydantic": ("pydantic", LATEST, "E92063"),
    "Zod": ("zod", LATEST, "408AFF"),
    "Swagger": ("swagger", LATEST, "85EA2D"),
    "Shopify": ("shopify", LATEST, "7AB55C"),
    "LiveKit": ("livekit", LATEST, "1F1F1F"),
    "Resend": ("resend", LATEST, "000000"),
    "Cal.com": ("caldotcom", LATEST, "292929"),
    "PyTorch": ("pytorch", LATEST, "EE4C2C"),
    "Hugging Face": ("huggingface", LATEST, "FFD21E"),
    "Sentence Transformers": (None, "ST", "FF6F00"),
    "Unsloth": (None, "Us", "3F9C6B"),
    "llama.cpp": (None, "llm", "1C1C1C"),
    "LangChain": ("langchain", LATEST, "1C3C3C"),
    "LlamaIndex": (None, "LI", "8B5CF6"),
    "Gemini": ("googlegemini", LATEST, "8E75B2"),
    "Amazon Bedrock": (None, "Br", "01A88D"),
    "Vertex AI": (None, "VA", "4285F4"),
    "Groq": (None, "Gq", "F55036"),
    "FAISS": (None, "FS", "0467DF"),
    "Qdrant": ("qdrant", LATEST, "DC244C"),
    "OpenCV": ("opencv", LATEST, "5C3EE8"),
    "PaddlePaddle": ("paddlepaddle", LATEST, "0062B0"),
    "pandas": ("pandas", LATEST, "150458"),
    "NumPy": ("numpy", LATEST, "4DABCF"),
    "SciPy": ("scipy", LATEST, "8CAAE6"),
    "Polars": ("polars", LATEST, "0075FF"),
    "scikit-learn": ("scikitlearn", LATEST, "F7931E"),
    "XGBoost": (None, "XG", "189FDD"),
    "LightGBM": (None, "LG", "3FA34D"),
    "statsmodels": (None, "sm", "4051B5"),
    "PyMC": (None, "PM", "1D6FA5"),
    "Stable-Baselines3": (None, "SB3", "2E7D32"),
    "NetworkX": (None, "NX", "2C7FB8"),
    "Plotly": ("plotly", LATEST, "7A76FF"),
    "Dash": (None, "Da", "119DFF"),
    "Streamlit": ("streamlit", LATEST, "FF4B4B"),
    "Jupyter": ("jupyter", LATEST, "F37626"),
    "MLflow": ("mlflow", LATEST, "0194E2"),
    "DVC": ("dvc", LATEST, "13ADC7"),
    "BentoML": ("bentoml", LATEST, "000000"),
    "Prefect": ("prefect", LATEST, "070E10"),
    "Feast": (None, "Fe", "E0461F"),
    "Evidently": (None, "Ev", "ED0400"),
    "Great Expectations": (None, "GX", "FF6310"),
    "Apache Kafka": ("apachekafka", LATEST, "231F20"),
    "Apache Spark": ("apachespark", LATEST, "E25A1C"),
    "dbt": (None, "dbt", "FF694B"),
    "DuckDB": ("duckdb", LATEST, "FFF000"),
    "PostgreSQL": ("postgresql", LATEST, "4169E1"),
    "Supabase": ("supabase", LATEST, "3FCF8E"),
    "Redis": ("redis", LATEST, "FF4438"),
    "SQLite": ("sqlite", LATEST, "003B57"),
    "Neo4j": ("neo4j", LATEST, "4581C3"),
    "Cloudflare Workers": ("cloudflareworkers", LATEST, "F38020"),
    "Vercel": ("vercel", LATEST, "000000"),
    "AWS": ("amazonaws", LEGACY, "232F3E"),
    "Google Cloud": ("googlecloud", LATEST, "4285F4"),
    "Docker": ("docker", LATEST, "2496ED"),
    "GitHub Actions": ("githubactions", LATEST, "2088FF"),
    "Codecov": ("codecov", LATEST, "F01F7A"),
    "pytest": ("pytest", LATEST, "0A9EDC"),
    "Vitest": ("vitest", LATEST, "00FF74"),
    "Playwright": (None, "Pw", "2EAD33"),
    "Ruff": ("ruff", LATEST, "D7FF64"),
    "mypy": (None, "my", "2A6DB2"),
    "ESLint": ("eslint", LATEST, "4B32C3"),
    "Prettier": ("prettier", LATEST, "F7B93E"),
    "pre-commit": ("precommit", LATEST, "FAB040"),
    "Maven": ("apachemaven", LATEST, "C71A36"),
    "npm": ("npm", LATEST, "CB3837"),
    "Git": ("git", LATEST, "F03C2E"),
    "GitHub": ("github", LATEST, "181717"),
}


def main():
    out = {}
    for name, (slug, version, hex_) in TECH.items():
        if slug is None:
            out[name] = {"monogram": version, "hex": hex_}
            continue
        url = f"https://cdn.jsdelivr.net/npm/simple-icons@{version}/icons/{slug}.svg"
        with urllib.request.urlopen(url, timeout=30) as r:
            path = re.search(r'<path d="([^"]+)"', r.read().decode()).group(1)
        out[name] = {"path": path, "hex": hex_}
    target = Path(__file__).with_name("icons.json")
    target.write_text(json.dumps(out, indent=1), encoding="utf-8")
    print(f"Wrote {len(out)} icons to {target}")


if __name__ == "__main__":
    main()
