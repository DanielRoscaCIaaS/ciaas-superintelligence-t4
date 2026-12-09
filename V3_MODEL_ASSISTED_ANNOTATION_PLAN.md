# V3 independent model-assisted annotation plan

This procedure accelerates the evidence review without representing an AI output as human verification. Annotator A and Annotator B use distinct open model weights, isolated processes and blinded packs. Neither receives the other output. Every record stores the model identifier and revision, the frozen prompt hash, raw response, response hash, parse result and elapsed time.

Recommended technical pilot:

- Annotator A: `Qwen/Qwen2.5-3B-Instruct`;
- Annotator B: `microsoft/Phi-3.5-mini-instruct`;
- deterministic decoding, temperature disabled;
- one record per generation and immediate persistent checkpoint;
- invalid JSON or schema mismatch remains unsubmitted and must be rerun or reviewed;
- agreement is scored before adjudication;
- adjudication must use the source evidence, both blinded outputs and a separately identified reviewer;
- the final report must say **independent model-assisted annotation**, not human annotation and not independent experimental replication.

The confirmatory experiment remains blocked until all 501 records and 2,774 steps have two valid submissions, adjudication is complete, the frozen corpus validates, equivalence groups pass review, and every remaining preflight gate is true.
