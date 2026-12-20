# Customer Support Answer Review
 
A small Python tool for rating chatbot replies with a written rubric, checking whether two reviewers agree, and summarizing failure types. Standard library only (Python 3.8+).
 
## Files
- `review_tool.py`: the command-line tool (storage, review, agreement, summary, export, demo)
- `examples.py`: 21 fictional questions, the information the system has, and candidate replies
- `ANNOTATION_GUIDE.md`: label definitions and borderline rules
 
## Quick start
```bash
python review_tool.py demo                       # simulated reviewers, full report
python review_tool.py init                       # load examples
python review_tool.py review --reviewer asha     # label answers yourself (q to quit, progress saves)
python review_tool.py review --reviewer ravi     # a second reviewer
python review_tool.py agreement --a asha --b ravi
python review_tool.py summary --reviewer asha
python review_tool.py export --out reviews.csv
```
 
## Where reviews are saved
Every label is saved immediately in `reviews.db` (a SQLite file) next to `review_tool.py`. One row per example per reviewer: the five labels plus the reason. The questions and replies are in a separate `examples` table in the same file.
 
To print one reviewer's saved reviews in PowerShell (replace `asha` with the reviewer name):
```powershell
python -c "import sqlite3; [print(r) for r in sqlite3.connect('reviews.db').execute('SELECT * FROM reviews WHERE reviewer=?', ('asha',))]"
```
Each line is: example_id, reviewer, accuracy, completeness, clarity, safety, tone, reason. If nothing prints, that reviewer has no saved reviews yet, or you are in a different folder from `reviews.db`.
 
Easier alternative: `python review_tool.py export --out reviews.csv`, then open the CSV in Excel.
 
## How it maps to the project
1. **Prepare examples**: `examples.py` has good replies and common failures.
2. **Set the rules**: `ANNOTATION_GUIDE.md`.
3. **Review answers**: five separate labels plus a one-sentence reason, stored in SQLite (`reviews.db`).
4. **Check consistency**: `agreement` reports raw agreement and Cohen's kappa per dimension and lists disagreements with both reasons.
5. **Use the results**: `summary` counts failure types; `export` gives a CSV.
 
## Notes
- The `demo` reviewers are simulated from an answer key in `examples.py`; the key is never shown to real reviewers.
- Cohen's kappa corrects for chance agreement. Agreement shows consistency, not correctness.
- When reviewers disagree, discuss, then update the guide. Do not silently change labels to raise the score.
 
