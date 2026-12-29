"""Run from project root: python ml/src/eda.py. Notebook uses identical code."""


# # Kisan Rahnuma V6 — Exploratory Data Analysis
# Ten reproducible visualizations using Pandas, NumPy, Matplotlib and Seaborn. The public Kaggle CSV originally contains only questions and answers. The exported Kaggle data contains derived crop mentions and word counts. The separate labeled KCC sample supplies real categories and Indian states. Neither represents current Pakistani crop disease prevalence.
# 

from pathlib import Path
import json
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS

ROOT = Path.cwd()
while not (ROOT/'backend/data').exists():
    if ROOT.parent == ROOT:
        raise RuntimeError('Open this notebook inside the project folder.')
    ROOT = ROOT.parent
DATA = ROOT/'backend/data'
ART = ROOT/'backend/artifacts'
FIG = ROOT/'ml/reports/figures'
FIG.mkdir(parents=True, exist_ok=True)
kaggle = pd.read_csv(DATA/'kaggle_queries.csv', keep_default_na=False)
labelled = pd.read_csv(DATA/'cleaned_queries.csv', keep_default_na=False)
audit = json.loads((ART/'kaggle_cleaning.json').read_text())
sns.set_theme(style='whitegrid', palette='crest')
print('Kaggle derived:', kaggle.shape, 'Labeled KCC:', labelled.shape)
print('Raw Kaggle columns:', audit['columns'])
print('Missing in original Kaggle:', audit['missing'])

def finish(name, title, xlabel, ylabel):
    plt.title(title)
    plt.xlabel(xlabel)
    plt.ylabel(ylabel)
    plt.tight_layout()
    plt.savefig(FIG / (name + '.png'), dpi=150, bbox_inches='tight')
    plt.show()
    plt.close()


# ## 1. Supported crop mentions — Kaggle
# Only explicitly named single-crop questions are retained. Counts indicate mentions in this selected dataset, not actual crop incidence.

crop = kaggle.crop.value_counts()
plt.figure(figsize=(7,4))
sns.barplot(x=crop.index, y=crop.values, hue=crop.index, legend=False)
finish('01_kaggle_crop','Kaggle: queries by named crop','Crop','Records')
print(crop.to_string())


# ## 2. Farmer question length — Kaggle
# Histograms reveal skew and typical query length. For readability, the plot excludes values above the 99th percentile, but summary statistics use all data.

plt.figure(figsize=(7,4))
sns.histplot(kaggle.question_length[kaggle.question_length <= kaggle.question_length.quantile(.99)], bins=25)
finish('02_kaggle_question_length','Kaggle: question length','Words','Records')
print(kaggle.question_length.describe().round(2).to_string())


# ## 3. Historical answer length — Kaggle
# No original advisory answers are reproduced. The derived length allows comparison with question length.

plt.figure(figsize=(7,4))
sns.histplot(kaggle.answer_length[kaggle.answer_length <= kaggle.answer_length.quantile(.99)], bins=25, color='#9b783a')
finish('03_kaggle_answer_length','Kaggle: answer length','Words','Records')
print(kaggle.answer_length.describe().round(2).to_string())


# ## 4. Comparison across crops — Kaggle
# A boxplot shows median, spread and outliers. Cotton has few observations; treat its distribution cautiously.

plt.figure(figsize=(7,4))
sns.boxplot(data=kaggle, x='crop', y='question_length', hue='crop', legend=False, showfliers=False)
finish('04_kaggle_boxplot','Kaggle: question length by crop (outliers hidden)','Crop','Words')
print(kaggle.groupby('crop').question_length.agg(['count','median','mean']).round(2).to_string())


# ## 5. Question and answer length relationship — Kaggle
# The scatter plot shows a reproducible sample of up to 2,000 rows. Pearson correlation is calculated with NumPy on all derived records.

sample = kaggle.sample(min(2000,len(kaggle)),random_state=42)
plt.figure(figsize=(7,4))
sns.scatterplot(data=sample,x='question_length',y='answer_length',alpha=.4,s=18)
finish('05_kaggle_scatter','Kaggle: question vs answer lengths','Question words','Answer words')
print('Pearson r:', round(float(np.corrcoef(kaggle.question_length,kaggle.answer_length)[0,1]),3))


# ## 6. Cleaning pipeline — Kaggle
# A large reduction is expected because the application is limited to three crops and duplicate questions are removed.

stages = pd.DataFrame(audit['stages'])
plt.figure(figsize=(8,4))
sns.barplot(data=stages,x='rows',y='stage',hue='stage',legend=False)
finish('06_kaggle_cleaning','Kaggle: cleaning stages','Rows','Stage')
print(stages.to_string(index=False))


# ## 7. Label distribution — labeled KCC
# Real existing query categories, used for the classification target. Imbalanced categories make macro F1 important.

counts = labelled.query_type.value_counts()
plt.figure(figsize=(8,4))
sns.barplot(x=counts.values,y=counts.index,hue=counts.index,legend=False)
finish('07_labelled_category','Labeled KCC: ML categories','Records','Category')
print(counts.to_string())


# ## 8. Geographic distribution — labeled KCC
# States refer to India. The top ten locations describe the local sample and are not Pakistani locations.

states = labelled.state.value_counts().head(10)
plt.figure(figsize=(8,4.5))
sns.barplot(x=states.values,y=states.index,hue=states.index,legend=False)
finish('08_labelled_states','Labeled KCC: top states','Records','State (India)')
print(states.to_string())


# ## 9. Crop-category relationship — labeled KCC
# The heatmap uses a count cross-tabulation. It reveals frequent combinations rather than causal relationships.

cross = pd.crosstab(labelled.crop,labelled.query_type)
plt.figure(figsize=(9,4))
sns.heatmap(cross,annot=True,fmt='d',cmap='Greens',cbar_kws={'label':'Records'})
plt.xticks(rotation=25,ha='right')
finish('09_labelled_heatmap','Labeled KCC: crop × query category','Query category','Crop')
print(cross.to_string())


# ## 10. Most frequent question words — labeled KCC
# Remove stop words and withheld text before counting. These are textual frequencies, not chemical recommendations.

questions = labelled.loc[~labelled.question.str.startswith('[Historical'), 'question']
words = questions.str.lower().str.findall(r'[a-z]{3,}').explode().dropna()
words = words[~words.isin(ENGLISH_STOP_WORDS)].value_counts().head(12)
plt.figure(figsize=(8,4.7))
sns.barplot(x=words.values,y=words.index,hue=words.index,legend=False)
finish('10_labelled_words','Labeled KCC: frequent question words','Mentions','Word')
print(words.to_string())


# ## Conclusions and limitations
# - Compare source schemas: Kaggle has no supplied category or location. Do not classify or map it as if those labels were observed.
# - Rice dominates the cleaned Kaggle sample. Cotton has very few observations; do not overgeneralize.
# - The labeled sample provides query categories for model training, not diagnosis labels. Its minority classes need careful evaluation.
# - Text word counts and crop mentions are derived features. The original Kaggle text and historical answers are not exported.
# - These are historical Indian records, not current measurements of Pakistani farms.
# 
