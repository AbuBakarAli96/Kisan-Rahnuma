"""Read two cleaned CSV snapshots once. No database or persisted chat history."""
from pathlib import Path
import pandas as pd
from ..core.config import DATA

COLUMNS = ['id','crop','query_type','question','answer','state','question_length',
           'answer_length','chemical_mentions','source']
SORT_COLUMNS = {'id':'id','newest':'id','crop':'crop','type':'query_type',
                'state':'state','question':'question','question_length':'question_length',
                'answer_length':'answer_length'}

class CsvRepository:
    def __init__(self, path=DATA/'cleaned_queries.csv'):
        frame = pd.read_csv(Path(path), keep_default_na=False)
        missing = set(COLUMNS) - set(frame.columns)
        if missing:
            raise ValueError(f'Missing columns: {missing}')
        self.frame = frame[COLUMNS].copy()
        for col in ['id','question_length','answer_length']:
            self.frame[col] = pd.to_numeric(self.frame[col], errors='raise').astype(int)
        if self.frame.empty or not self.frame.id.is_unique:
            raise ValueError('CSV must contain unique IDs and at least one row.')
        self.frame = self.frame.sort_values('id').reset_index(drop=True)

    @property
    def row_count(self):
        return len(self.frame)

    def options(self):
        return {key: sorted(v for v in self.frame[col].unique().tolist() if v)
                for key, col in [('crops','crop'),('types','query_type'),('states','state')]}

    def filtered(self, crop=None, type=None, state=None, search=None):
        result = self.frame
        for col, value in [('crop',crop),('query_type',type),('state',state)]:
            if value:
                result = result[result[col].eq(value)]
        if search:
            mask = (result.question.str.contains(search, case=False, regex=False)
                    | result.query_type.str.contains(search, case=False, regex=False)
                    | result.crop.str.contains(search, case=False, regex=False))
            result = result[mask]
        return result.copy()

    def records(self, crop=None, type=None, state=None, search=None, sort='id', page=1, page_size=20):
        frame = self.filtered(crop,type,state,search)
        frame = frame.sort_values(SORT_COLUMNS[sort], ascending=sort!='newest', kind='stable')
        start = (page-1)*page_size
        cols = ['id','crop','query_type','question','state','question_length','answer_length','source']
        return {'rows':frame.iloc[start:start+page_size][cols].to_dict('records'),
                'total':len(frame),'page':page,'page_size':page_size}
