# Multi-Domain Support Triage Challenge

A terminal-based support triage agent for HackerRank, Claude, and Visa support tickets. The agent uses retrieval-augmented generation (RAG) with strict escalation and explainable logs to ensure safe, grounded, and reproducible responses.

## Features
- **Multi-domain:** Handles support tickets for HackerRank, Claude, and Visa.
- **Retrieval-Augmented Generation:** Answers are strictly grounded in the provided support corpus (`data/corpus/`).
- **Strict Escalation:** High-risk, sensitive, or unsupported tickets are escalated with clear justification.
- **Explainable Logs:** All decisions and retrievals are logged in `output/log.txt`.
- **Deterministic & Reproducible:** No random sampling; all dependencies are pinned in `requirements.txt`.
- **Modular Design:** Clear separation of classification, retrieval, risk, response, and logging modules.

## Setup
1. Clone the repository and navigate to the project directory.
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Ensure your support corpus files are in `data/corpus/`.

## Usage
To process support tickets:
```bash
python main.py --input support_tickets/support_tickets/support_tickets.csv --output support_tickets/output.csv
```
- Output CSV will be saved to `support_tickets/output.csv`.
- Logs are written to `output/log.txt`.

## Input/Output
- **Input:** CSV with columns: `issue`, `subject`, `company` (see `sample_support_tickets.csv` for format)
- **Output:** CSV with columns: `status`, `product_area`, `response`, `justification`, `request_type`

## Notes
- The agent never hallucinates or fabricates answers. If unsure, it escalates.
- All responses are traceable to the support corpus.

## License
Specify your license here (e.g., MIT, Apache 2.0, etc.)

---

For questions or improvements, open an issue or pull request.
