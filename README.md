# Scientific Claim Source Retrieval

## 1. Introduction

Scientific Claim Source Retrieval is an Information Retrieval project that aims to identify the scientific paper referred to by a given tweet.

The system retrieves relevant papers from a fixed collection of 7,718 CORD-19 research papers. Given an input tweet, it generates a ranked list of the top five candidate papers, represented by their `cord_uid` identifiers.

The project explores traditional lexical retrieval, semantic dense retrieval, and rank fusion techniques to improve retrieval effectiveness.

The primary evaluation metric is **Mean Reciprocal Rank at 5 (MRR@5)**.

### Dataset Description

The project uses the following datasets:

| Dataset | Number of Records | Description |
|---|---:|---|
| Paper Collection | 7,718 | Scientific papers containing titles and abstracts |
| Training Set | 12,853 | Tweet-paper relevance pairs |
| Development Set | 1,400 | Used for model evaluation and parameter tuning |
| Test Set | 1,446 | Used for final predictions and evaluation |

## 2. Method

The proposed retrieval system combines multiple retrieval approaches using a rank fusion strategy.

### 2.1 Data Preprocessing

The following preprocessing steps were performed:

- Loaded the CORD-19 paper collection and query datasets.
- Combined paper titles and abstracts to construct searchable document text.
- Validated dataset dimensions, required columns, missing values, and paper identifiers.
- Converted paper identifiers and query identifiers into consistent string formats.
- Preserved the supplied dataset annotations.

### 2.2 TF-IDF Retrieval

TF-IDF (Term Frequency–Inverse Document Frequency) represents documents based on the importance of their terms.

The implementation uses:

- English stop-word removal.
- Unigrams and bigrams.
- Sublinear term frequency.
- Maximum vocabulary size of 200,000 features.
- Cosine similarity for ranking relevant scientific papers.

### 2.3 BM25 Retrieval

BM25 is a probabilistic ranking function commonly used in Information Retrieval.

It ranks documents based on query-term relevance, term frequency, and document-length normalization.

The `rank-bm25` library is used to generate ranked paper candidates.

### 2.4 Dense Retrieval

Dense retrieval captures semantic relationships between tweets and scientific papers using sentence embeddings.

The project uses the open-source Sentence Transformer model:

`sentence-transformers/all-MiniLM-L6-v2`

Tweets and paper documents are encoded into dense vector representations. Normalized embeddings are compared using cosine similarity to identify semantically relevant papers.

### 2.5 Reciprocal Rank Fusion (RRF)

Reciprocal Rank Fusion combines rankings produced by multiple retrieval systems.

The fusion score is calculated as:

$$
RRF(d) = \sum_{r \in R} \frac{1}{k + rank_r(d)}
$$

Where:

- \(d\) represents a candidate document.
- \(R\) represents the set of retrieval rankings.
- \(k\) is the RRF parameter.
-  rank_r(d) represents the rank of document d in ranking r.

Different values of \(k\) were evaluated using the development dataset.

The selected configuration combines TF-IDF, BM25, and dense retrieval using **Three-way RRF with \(k=10\)**.

### 2.6 Cross-Encoder Experiment

An additional reranking experiment was conducted using the cross-encoder model:

`cross-encoder/ms-marco-MiniLM-L-6-v2`

The cross-encoder evaluates query-document pairs and reranks the top 100 candidate papers based on relevance scores.

Its performance was compared with the selected RRF model.

## 3. Results

### 3.1 Individual Retrieval and Fusion Results

The following table presents the development-set MRR@5 results.

| Method | Development MRR@5 |
|---|---:|
| TF-IDF | 0.6130 |
| BM25 | 0.6279 |
| Dense Retrieval | 0.4866 |
| Two-way RRF (k=60) | 0.6365 |
| Three-way RRF (k=60) | 0.6298 |
| Cross-Encoder Reranking | 0.6267 |
| **Three-way RRF (k=10)** | **0.6529** |

Three-way RRF with \(k=10\) achieved the highest development MRR@5 among the evaluated approaches and was selected as the final retrieval configuration.

### 3.2 RRF Parameter Tuning

The RRF parameter was tuned using the development dataset.

| RRF Parameter (k) | Development MRR@5 |
|---:|---:|
| 10 | **0.6529** |
| 20 | 0.6449 |
| 30 | 0.6396 |
| 40 | 0.6346 |
| 60 | 0.6298 |
| 80 | 0.6278 |
| 100 | 0.6275 |

The best development performance was obtained with \(k=10\).

### 3.3 Final Development and Test Evaluation

The selected three-way RRF model was evaluated on the development and test datasets.

| Metric | Development Set | Test Set |
|---|---:|---:|
| MRR@1 | 0.5900 | 0.4765 |
| MRR@5 | **0.6529** | **0.5481** |
| MRR@10 | 0.6589 | 0.5481 |

The final test evaluation was performed after freezing the selected retrieval configuration. Test-gold labels were used only for final scoring and were not used for model training or parameter tuning.

**Note:** The final test prediction file contains five candidates per query. Therefore, test MRR@10 is equal to test MRR@5.

### 3.4 Candidate Retrieval and Error Analysis

The development-set error analysis produced the following results:

| Evaluation Measure | Result |
|---|---:|
| Total Development Queries | 1,400 |
| Correctly Retrieved within Top 5 | 1,050 |
| Top-5 Retrieval Success Rate | 75% |
| Candidate Retrieval Failures | 126 |
| Ranking Failures | 224 |
| Candidate Recall@100 | 91.00% |

Candidate retrieval failures occurred when the relevant paper was absent from the top 100 candidates.

Ranking failures occurred when the correct paper was present in the top 100 candidates but ranked below the top five positions.

These results highlight two important limitations of the system: candidate generation quality and final ranking effectiveness.

### 3.5 Prediction Output Validation

The final test prediction file was generated and validated successfully.

| Validation Check | Result |
|---|---|
| Total Test Predictions | 1,446 |
| Predictions per Query | 5 |
| Missing Predictions | 0 |
| Unique Paper IDs per Query | 5 |
| All Predicted IDs Present in Collection | Yes |
| Duplicate Post IDs | 0 |

All prediction validation checks passed successfully.

## 4. Discussion

The experiments demonstrate the effectiveness of combining different Information Retrieval approaches.

- **TF-IDF:** Provides a strong lexical baseline by identifying important terms in tweets and scientific documents.
- **BM25:** Improves lexical ranking through term-frequency and document-length normalization.
- **Dense Retrieval:** Captures semantic similarity between tweets and scientific papers but performed less effectively than the lexical approaches on this dataset.
- **Reciprocal Rank Fusion:** Combines complementary rankings from multiple retrieval methods and achieved the best development performance.
- **Cross-Encoder Reranking:** Provides an additional relevance-based ranking approach but did not outperform the selected RRF configuration.

The selected three-way RRF model achieved a development MRR@5 of **0.6529** and a final test MRR@5 of **0.5481**.

The difference between development and test performance indicates that generalization remains a challenge.

The error analysis identified two major sources of unsuccessful retrieval:

1. Failure to retrieve the relevant paper during candidate generation.
2. Failure to rank the relevant paper within the top five positions.

Future improvements could explore better semantic representations, query expansion, improved candidate generation, and more effective reranking strategies.

## 5. How to run

### Requirements

The project uses Python and the following major libraries:

- NumPy
- Pandas
- SciPy
- Scikit-learn
- rank-bm25
- Sentence Transformers
- PyTorch
- Transformers
- Matplotlib
- tqdm

### Installation

Clone the repository:

```bash
git clone https://github.com/GandeRani/Scientific-Claim-Source-Retrieval.git
cd Scientific-Claim-Source-Retrieval
```

Install the required dependencies:

```bash
pip install -r requirements.txt
```

### Dataset Setup

Obtain the required input files from the provided dataset:

- `subtask4b_collection_data.pkl`
- `subtask4b_query_tweets_train.tsv`
- `subtask4b_query_tweets_dev.tsv`
- `subtask4b_query_tweets_test.tsv`

Upload these files when prompted by the notebook.

The test-gold file is not required to generate test predictions. It is needed only to reproduce the final test evaluation and is not included in the repository.

### Running the Notebook

1. Open `Scientific_Claim_Source_Retrieval.ipynb` in Google Colab.
2. Upload the required dataset files.
3. Execute the notebook cells in order.
4. The notebook builds the retrieval indexes and evaluates the retrieval methods.
5. RRF parameter tuning is performed using development data.
6. The selected retrieval configuration generates the final test predictions.
7. Prediction files are saved in the `results/` directory.

### Output Format

The system generates TSV files containing two columns:

- `post_id`: Identifier of the input tweet.
- `preds`: A list of five ranked `cord_uid` paper identifiers.

Generated files:

```text
results/
├── dev_predictions.tsv
└── test_predictions.tsv
```

The evaluation script used for final scoring is included as:

`evaluate_4b.py`

## 6. Team

The project was collaboratively developed by the following five members.

| Team Member | Roll Number | Contribution |
|---|---|---|
| Hari Chandana Pirishetti | 24AI10026 | Dataset loading, preprocessing, cleaning, and validation |
| Hansini Arangi | 24AI10018 | TF-IDF retrieval implementation, experimentation, and evaluation |
| Oindrila | 24AI10040 | BM25 retrieval implementation, experimentation, and evaluation |
| Gande Rani | 24AI10008 | Dense retrieval, Reciprocal Rank Fusion (RRF), parameter tuning, and model comparison |
| Bhukya Saidulu | 24AI10002 | Cross-encoder experiment, development error analysis, final test evaluation, and documentation |
