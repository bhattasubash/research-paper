# zhang_shasha_1989 — Simple Fast Algorithms for the Editing Distance Between Trees and Related Problems

- **Verified**: full text
- **Source Status**: LOCAL PDF EXTRACTED (research/papers/Simple_Fast_Algorithms_for_the_Editing_Distance_Be.pdf, 18 pp.)
- **PDF / Reference URL**: https://doi.org/10.1137/0218082
- **Title**: Simple Fast Algorithms for the Editing Distance Between Trees and Related Problems
- **Authors**: Kaizhong Zhang, Dennis Shasha
- **Year**: 1989
- **Venue / arXiv ID**: SIAM Journal on Computing, 18(6), 1245–1262 (December 1989)

## Study Summary
- **Task**: Exact dynamic-programming edit distance between ordered labeled trees under insert, delete, and relabel operations.
- **Models Tested**: N/A (algorithmic foundation).
- **Conditions**: N/A
- **Metrics**: Exact ordered tree edit distance (adopted as `DHI-Layout` in `score_pages.py` via postorder traversal and `keyroots`).
- **Key Results (with numbers)**: Establishes `O(|T1| * |T2| * min(depth(T1), leaves(T1)) * min(depth(T2), leaves(T2)))` time and `O(|T1| * |T2|)` space complexity (Theorem 2, p. 1253).
- **Stated Limitations**: Ordered sibling constraint makes distance sensitive to node ordering and tree size without normalization.

## Relevance to Hypotheses
- **H1/H2/H3**: **context** — Algorithmic definition of ordered labeled tree edit distance used for normalized `DHI-Layout`.

## Short Quote (< 25 words)
- "The distance between two ordered trees is considered to be the weighted number of edit operations (insert, delete, and modify)" (Abstract, p. 1245)
