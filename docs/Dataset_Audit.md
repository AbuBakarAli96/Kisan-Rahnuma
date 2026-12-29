# Phase 0 audit — 29 December 2026

The workspace contained the supplied Markdown plan only. No previous code or repository existed, so project files are **New**. No authentication, user tables, passwords or secret API keys were added. The raw dataset files are omitted from the archive and ignored by Git.

## Sources inspected
- Hugging Face: https://huggingface.co/datasets/AnmolNimmala0/KCC-cleaned-english-dataset
  - Revision 738ca6fc07497fb40fc9299823cce59c3e0db426; train.parquet, 214,770,897 bytes, 3,065,441 rows.
  - Fields include KCCCallID, Season, Sector, Category, Crop, QueryType, QueryText, KccAns, StateName, DistrictName, BlockName, CreatedOn and codes/year/month. Required fields confirmed in actual downloaded Parquet.
  - Dataset card did not declare explicit license. Local educational use only pending review; no public hosting.
- Kaggle: https://www.kaggle.com/datasets/daskoushik/farmers-call-query-data-qa
  - Version 5; questionsv4.csv, 178,939 rows and two fields: questions, answers. Kaggle API lists license CC0: Public Domain. No crop/state/type fields. No use as fabricated classifier labels.
  - Explicit single-crop text matches used for historical retrieval candidate set; SHA-256 deterministic independent split and exact deduplication.
- Indian records, not Pakistani data. No collection of current Pakistani farm problems.

## Cleaning choices and limitations
Only supported agronomic labels retained. Numeric QueryType 187, ambiguous combined biological categories, non-farming and other unsupported types dropped; original categories with closely overlapping meanings merged (see cleaning.json). Keep one normalized unique question globally to avoid exact duplicate split leakage. Heuristic redaction for phones, email and explicitly introduced names; not a comprehensive privacy audit. Original answers withheld while deriving length and historical term counts; dosage-bearing question text is suppressed in the query display and excluded from historical retrieval. Sample capped at 30,000 with seed 42, not population representative. Do not publish the dataset or model before licensing, personal-data and expert review.

## Chemical safety
Treatment CSV deliberately empty because product registration, current restrictions and problem-specific labels have not been verified. Source catalog consists of paraphrased diagnostic / monitoring summaries; no chemical application instructions. Historic answer text is withheld completely.

## CSV-only revision
The application-facing file is now backend/data/cleaned_queries.csv. All 30,000 rows and 10 columns were checked against the previous shipped dataset before removing the old storage file. Model splits, EDA source sample, masked historical text and treatment safety constraints are unchanged.

## V6 IDS Semester Edition
The earlier audit describes prior revisions. V6 does not use a historical question retrieval index or treatment CSV. Kaggle Q&A is a separate data analysis source. See backend/artifacts/kaggle_cleaning.json and ml/src/prepare_kaggle.py. Original 178,939 rows cleaned to 7,949 explicitly single-supported-crop records (rice 7,760, wheat 178, cotton 11). No original Kaggle text or unobserved categories/locations exported. Labeled CSV and model remain from the original 30,000-record educational sample, with the same rights/privacy caveat. 66 curated passages indexed separately; only these drive agricultural guidance.

Data dictionary: id = local sequential record; crop = actual source label (labeled KCC) or explicit crop mention (Kaggle); query_type = normalized actual label, absent for Kaggle; state = historical Indian region, absent for Kaggle; question = limited redacted/suppressed labeled question or withheld Kaggle text; answer = withheld historical response; question_length/answer_length = word counts; chemical_mentions = prior labeled analysis metadata, not advice; source = dataset designation. Record IDs are not shared across sources. No synthetic labels are used.
