"""Export the cleaned data to the read-only CSV used by the application."""
import pandas as pd
from common import DATA, PROCESSED, safe_display_question

COLUMNS = [
    'id', 'crop', 'query_type', 'question', 'answer', 'state',
    'question_length', 'answer_length', 'chemical_mentions', 'source',
]

def main():
    df = pd.read_csv(PROCESSED / 'queries.csv', keep_default_na=False)
    df.insert(0, 'id', range(1, len(df) + 1))
    # Do not expose raw historical answers or dose-bearing questions.
    df['question'] = df['question'].map(safe_display_question)
    export = df[COLUMNS]
    DATA.mkdir(parents=True, exist_ok=True)
    target = DATA / 'cleaned_queries.csv'
    temporary = target.with_suffix('.csv.tmp')
    export.to_csv(temporary, index=False, encoding='utf-8')
    temporary.replace(target)
    print(f'Exported {len(export):,} records to {target}')

if __name__ == '__main__':
    main()
