# EDA findings — actual V6 outputs
The EDA script and 02_eda.ipynb produce ten figures from cleaned CSVs.
1. Kaggle crop mentions: rice 7,760; wheat 178; cotton 11 (7,949 total). Filtering/source composition creates imbalance.
2. Kaggle question length: mean 8.50 words, median 8. Histogram clipped at 99th percentile for readability.
3. Kaggle answer length: mean 12.99 words, median 10; more variable than questions.
4. Crop-wise question length medians: cotton 7, rice 8, wheat 7; only 11 cotton observations.
5. Question/answer length: full derived-data Pearson r = 0.371. Positive but not strongly deterministic.
6. Kaggle cleaning: 178,939 original rows; 178,815 nonempty pairs; 83,335 distinct questions of sufficient length; 7,949 explicitly single-crop queries. Raw file has just two columns.
7. Labeled categories: Plant Protection 12,208; Nutrient Management 6,395; Seeds & Varieties 4,812; Cultural Practices 4,074; Weed Management 2,267; Water Management 244.
8. Labeled state counts: Odisha largest, 8,802; West Bengal 3,899. These locations are in India.
9. Crop vs category heatmap: rice–Plant Protection largest cell (9,605). Historical inquiries, not disease prevalence.
10. Frequent labeled question words: paddy 14,485; asking 5,608; control 4,391. Counts of occurrences, not recommendations.
See eda_output.txt and figures/*.png. Samples are not representative of current farmers.
