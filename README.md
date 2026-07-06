## Workspace Architecture Overview
This workspace is designed to transform isolated, manual departmental data silos into an automated business intelligence ecosystem. It provides database modeling, programmatic data validation, scheduled visualization specifications, and a conversational semantic analytical agent layer.

### System Components Breakdown

1. **Part 1: SQL & Data Modelling (`/part1_sql_and_modeling`)**
   * Contains professional SQL solutions optimizing relational layout filters and aggregate parameters for active Construction and FM stages.
   * Outlines a native Microsoft Fabric Star Schema layout supporting high-performance Delta Parquet storage models.

2. **Part 2: Robust Python Pipeline (`/part2_python_pipeline`)**
   * A modular ETL application equipped with comprehensive schema integrity validation checking for null fields or orphaned references.
   * Engineering layer that normalizes varied datetimes and automatically computes financial and operational risk deltas.

3. **Part 3: Power BI Architecture (`/part3_powerbi`)**
   * Advanced automated data model separation utilizing clean Power Query (M) scripting steps to normalize unaligned transaction grains.
   * Defines analytical DAX metrics and outlines an automated alert integration using data-driven Power Automate notification pathways.

4. **Part 4: Autonomous Executive AI Agent (`/part4_ai_agent`)**
   * A dual-engine execution application designed to fulfill executive requirements.
   * Generates a structural 9:00 AM push summary tracking critical portfolio anomalies and provides an interactive command-line interface to route semantic portfolio calculations without risking numerical hallucination.

---

## Quickstart Workspace Execution Guide

### 1. Environment Setup
Ensure you have Python 3.11+ installed locally. Open your VS Code terminal and configure dependencies:
```bash
# Navigate to the Python Pipeline directory
cd part2_python_pipeline

# Install the verified framework dependencies
pip install -r requirements.txt