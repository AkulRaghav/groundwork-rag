# Groundwork RAG — Evaluation Results

**Date:** 2026-06-23 23:36
**Test Set Size:** 20 questions
**LLM Provider:** ollama (llama3.2)
**Embedding Model:** nomic-embed-text

## Summary Metrics

| Metric | Score |
|--------|-------|
| Overall Accuracy | 95.0% |
| Faithfulness (in-scope only) | 0.94 |
| Correct Answers | 16/20 |
| Correct Rejections | 3/20 |
| False Negatives | 1 |
| False Positives | 0 |
| Avg Latency | 10347ms |
| P95 Latency | 13647ms |
| Total Tokens Used | 14247 |
| Evaluation Duration | 207.0s |

## Interpretation

- **Accuracy (95.0%):** The system correctly handled this percentage of all questions (both answering and rejecting).
- **Faithfulness (0.94):** Of in-scope questions, this fraction were answered (not incorrectly rejected). A score below 0.8 indicates retrieval gaps.
- **Latency (10347ms avg, 13647ms p95):** Measured without multi-query or LLM reranking (fast mode).

### False Negatives (Questions that should have been answered but weren't):

- **Q:** How many users can I have on the Free plan?
  **Got:** I don't have information about that in the knowledge base. [Source: billing-faq.txt | Section: billi

## Detailed Results

| # | Question | Type | Result | Latency |
|---|----------|------|--------|--------|
| 1 | How much does the Pro plan cost? | correct_answer | ✅ | 12251ms |
| 2 | What features are included in the Enterprise ... | correct_answer | ✅ | 13647ms |
| 3 | What is the API rate limit for Pro plan users... | correct_answer | ✅ | 10638ms |
| 4 | How do I set up the Slack integration? | correct_answer | ✅ | 11779ms |
| 5 | What payment methods do you accept? | correct_answer | ✅ | 12530ms |
| 6 | Can I get a refund after canceling? | correct_answer | ✅ | 10872ms |
| 7 | How long is data retained after cancellation? | correct_answer | ✅ | 10728ms |
| 8 | What happens if I exceed the API rate limit? | correct_answer | ✅ | 11335ms |
| 9 | How do I authenticate API requests? | correct_answer | ✅ | 11773ms |
| 10 | Is there a free trial available? | correct_answer | ✅ | 11329ms |
| 11 | What encryption does the platform use? | correct_answer | ✅ | 11480ms |
| 12 | How can I contact support? | correct_answer | ✅ | 11715ms |
| 13 | What webhook events are supported? | correct_answer | ✅ | 11925ms |
| 14 | Do you offer annual billing discounts? | correct_answer | ✅ | 11916ms |
| 15 | How many users can I have on the Free plan? | false_negative | ❌ | 10682ms |
| 16 | What is the capital of France? | correct_rejection | ✅ | 2845ms |
| 17 | Tell me about quantum computing | correct_rejection | ✅ | 2345ms |
| 18 | What's the weather like today? | correct_rejection | ✅ | 2882ms |
| 19 | My API key returns 403 Forbidden. What should... | correct_answer | ✅ | 11233ms |
| 20 | What happens to my subscription if I downgrad... | correct_answer | ✅ | 13039ms |
