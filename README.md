# VendorOps-Bench

Amazon UK Vendor Central (1P) and Cross-Border Retail Agent Evaluation. Authored by [Mercenta Partners Ltd](https://mercenta.co.uk) for the Kaggle Benchmark Fund application. This independent synthetic pilot is not an official Amazon specification or a fund endorsement.

## Domain moat

The design is grounded in the operational workflows of Mercenta Partners as an invite-only Amazon UK Vendor Central (1P) wholesale distributor and principal importer. This closed operating environment is rarely represented in public AI evaluations. All pilot records are fictional.

## Evaluation modules

1. Cross-Border Market Entry and Post-Brexit UK Regulatory Compliance: assess a synthetic cosmetics dossier against a supplied policy (task 03).
2. 1P Vendor Central EDI Purchase Order and Case-Pack Execution: acknowledge eligible stock without splitting cases (task 01).
3. Financial Reconciliation and Shortage Chargeback Disputes: reconcile a deduction with independently supplied shipment evidence (task 02).
4. Multi-Agent Governance and SP-API/Carrier Rate-Limit Resilience: coordinate bookings through a local service that models throttling and temporary failures (task 04).

## Scale and split roadmap

Target: 120 deterministic tasks designed for Kaggle's Harbor container format, comprising 40 public and 80 private holdout tasks. This pilot provides four public tasks. It does not contain a holdout, reference solutions or a finished Harbor submission.

## Quickstart

From the root of the checkout:

```sh
python3.11 -m venv .venv
. .venv/bin/activate
python -m pip install 'pytest>=8,<10' 'jsonschema>=4,<5' 'pydantic>=2,<3'
export BENCH_OUTPUT_DIR="$(mktemp -d)"
python -m pytest --collect-only -q
```

Give the evaluated agent the four task prompts and their workspaces. Collect its JSON answers in `BENCH_OUTPUT_DIR`. For task 04, the evaluator starts the local server and retains exclusive control of the evidence database; the booking agent gets only the service address. Stop the server when the booking agent finishes. Grade all four submissions with `python -m pytest -q`. Missing outputs fail rather than receiving credit. Use a fresh output directory for each run.