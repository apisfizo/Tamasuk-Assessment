# Tamasuk Portfolio Health Dashboard: Architectural & Design Specification
**Target Audience:** Chief Financial Officer (CFO) & Executive Leadership Team  
**Data Source:** `tamasuk_consolidated_report.csv`  

---

## 1. Power BI Internal Data Model Architecture
Loading a flat, wide denormalized dataset directly into Power BI creates critical granularity mismatches by forcing monthly financial snapshots, atomic construction milestones, and multi-line facility asset contracts onto the same evaluation row.

To maximize performance within Microsoft Fabric’s VertiPaq storage engine and guarantee clean filter propagation, the data model inside Power BI is normalized into a highly performant **Star Schema**:

### Dimension Tables
1.  **`Dim_Project`**: Contains master descriptive project attributes. 
    * *Attributes*: `project_id` (PK), `project_name`, `sector`, `stage`, `co_investor`, `tamasuk_equity_pct`, `financial_close_date`.
2.  **`Dim_Date`**: A standard enterprise calendar table.
    * *Attributes*: `date_id` (PK), `calendar_date`, `year`, `quarter`, `month_number`, `month_name`.

### Fact Tables (Separated by Transactional Grain)
1.  **`Fact_Finance`**: Tracks monthly performance. 
    * *Grain*: One row per project per report month.
    * *Attributes*: `finance_id` (PK), `project_id` (FK), `report_month` (FK), `budget_myr`, `actual_spend_myr`, `cost_category`, `approved_by`, `variance_myr`, `overspent`.
2.  **`Fact_Milestones`**: Tracks engineering and construction timeline progress.
    * *Grain*: One row per milestone per project.
    * *Attributes*: `milestone_id` (PK), `project_id` (FK), `planned_date` (FK), `actual_date` (FK), `milestone_name`, `milestone_status`, `contractor`.
3.  **`Fact_FM_Operations`**: Tracks ongoing facility asset metrics and maintenance lifecycles.
    * *Grain*: One row per asset contract per project.
    * *Attributes*: `asset_id` (PK), `project_id` (FK), `service_contract_start` (FK), `service_contract_expiry` (FK), `asset_name`, `asset_type`, `service_contract_vendor`, `contract_value_myr`, `fm_manager`, `days_to_service_expiry`.

### Model Relationships Mapping
* `Dim_Project[project_id]` `1 ─── *` `Fact_Finance[project_id]` (Active, Single Direction)
* `Dim_Project[project_id]` `1 ─── *` `Fact_Milestones[project_id]` (Active, Single Direction)
* `Dim_Project[project_id]` `1 ─── *` `Fact_FM_Operations[project_id]` (Active, Single Direction)
* `Dim_Date[calendar_date]` `1 ─── *` `Fact_Finance[report_month]` (Active, Single Direction)

---

## 2. Power Query (M) Normalization Scripts
The following operational M-code transformations extract and split the distinct entity layers from the centralized source file path parameter (`SourceDataPath`):

### Dim_Project Extraction
```powerquery
let
    Source = Csv.Document(File.Contents(SourceDataPath),[Delimiter=",", Columns=31, Encoding=65001, QuoteStyle=QuoteStyle.None]),
    PromoteHeaders = Table.PromoteHeaders(Source, [PromoteAllScalarTypes=true]),
    SelectColumns = Table.SelectColumns(PromoteHeaders,{"project_id", "project_name", "sector", "stage", "total_project_value_myr", "tamasuk_equity_pct", "tamasuk_equity_myr", "co_investor", "target_irr_pct", "financial_close_date"}),
    RemoveDuplicates = Table.Distinct(SelectColumns, {"project_id"}),
    ChangeTypes = Table.TransformColumnTypes(RemoveDuplicates,{{"total_project_value_myr", Int64.Type}, {"tamasuk_equity_pct", type number}, {"tamasuk_equity_myr", Int64.Type}, {"target_irr_pct", type number}, {"financial_close_date", type date}})
in
    ChangeTypes

### Fact_Finance Extraction

let
    Source = Csv.Document(File.Contents(SourceDataPath),[Delimiter=",", Columns=31, Encoding=65001, QuoteStyle=QuoteStyle.None]),
    PromoteHeaders = Table.PromoteHeaders(Source, [PromoteAllScalarTypes=true]),
    SelectColumns = Table.SelectColumns(PromoteHeaders,{"project_id", "report_month", "budget_myr", "actual_spend_myr", "cost_category", "approved_by", "variance_myr", "overspent"}),
    FilterNulls = Table.SelectRows(SelectColumns, each ([report_month] <> "") and ([budget_myr] <> "")),
    RemoveDuplicates = Table.Distinct(FilterNulls),
    ChangeTypes = Table.TransformColumnTypes(RemoveDuplicates,{{"report_month", type date}, {"budget_myr", Int64.Type}, {"actual_spend_myr", Int64.Type}, {"variance_myr", Int64.Type}, {"overspent", type logical}})
in
    ChangeTypes

### Fact_Milestones Extraction

let
    Source = Csv.Document(File.Contents(SourceDataPath),[Delimiter=",", Columns=31, Encoding=65001, QuoteStyle=QuoteStyle.None]),
    PromoteHeaders = Table.PromoteHeaders(Source, [PromoteAllScalarTypes=true]),
    SelectColumns = Table.SelectColumns(PromoteHeaders,{"project_id", "milestone_name", "planned_date", "actual_date", "milestone_status", "contractor"}),
    FilterNulls = Table.SelectRows(SelectColumns, each ([milestone_name] <> "")),
    RemoveDuplicates = Table.Distinct(FilterNulls),
    ChangeTypes = Table.TransformColumnTypes(RemoveDuplicates,{{"planned_date", type date}, {"actual_date", type date}, {"milestone_status", type text}, {"contractor", type text}})
in
    ChangeTypes

### Fact_FM_Operations Extraction

let
    Source = Csv.Document(File.Contents(SourceDataPath),[Delimiter=",", Columns=31, Encoding=65001, QuoteStyle=QuoteStyle.None]),
    PromoteHeaders = Table.PromoteHeaders(Source, [PromoteAllScalarTypes=true]),
    SelectColumns = Table.SelectColumns(PromoteHeaders,{"project_id", "asset_id", "asset_name", "asset_type", "service_contract_vendor", "service_contract_start", "service_contract_expiry", "contract_value_myr", "fm_manager", "days_to_service_expiry"}),
    FilterNulls = Table.SelectRows(SelectColumns, each ([asset_id] <> "")),
    RemoveDuplicates = Table.Distinct(FilterNulls),
    ChangeTypes = Table.TransformColumnTypes(RemoveDuplicates,{{"service_contract_start", type date}, {"service_contract_expiry", type date}, {"contract_value_myr", Int64.Type}, {"days_to_service_expiry", Int64.Type}})
in
    ChangeTypes


## 3. Calculated Measures (DAX Implementation)

// Aggregates variances
Total Variance MYR = SUM(Fact_Finance[actual_spend_myr]) - SUM(Fact_Finance[budget_myr]) 

// Schedule risk
Delayed Milestones Count = 
CALCULATE(
    COUNT(Fact_Milestones[milestone_name]),
    Fact_Milestones[milestone_status] = "Delayed"
)

// Continuity risk
FM Contracts At Risk Count = 
CALCULATE(
    COUNT(Fact_FM_Operations[asset_id]),
    Fact_FM_Operations[days_to_service_expiry] >= 0 && Fact_FM_Operations[days_to_service_expiry] <= 60
)

---

## 4. Visual Layout & Canvas Architecture
[cite_start]The dashboard utilizes an executive Z-pattern grid layout to prioritize critical portfolio exceptions[cite: 64]:

### Global Filter Panel (Left Sidebar Anchor)
* [cite_start]**Filters**: Sector, Stage, and Co-Investor dropdown selectors[cite: 32, 65].

### Core Reporting Visuals
| Layout Position | Visual Type | Data Fields / Metrics Shown | Purpose |
| :--- | :--- | :--- | :--- |
| **Top Banner** | **Multi-Row KPI Cards** | [cite_start]Total Portfolio Value, Total Equity Exposure, `[Total Variance MYR]`, `[Delayed Milestones Count]`, `[FM Contracts At Risk Count]`[cite: 64]. | [cite_start]Instant, 3-second overview of high-level portfolio health[cite: 64]. |
| **Middle Left** | **Clustered Column & Line Combo** | [cite_start]*X-Axis*: Sector<br>*Columns*: `SUM(tamasuk_equity_myr)` <br>*Line*: `[Total Variance MYR]`[cite: 64]. | [cite_start]Directly contrasts deployed capital against financial overruns by sector[cite: 64]. |
| **Middle Right** | **Matrix Table Heatmap** | [cite_start]*Rows*: `project_name`<br>*Columns*: `milestone_name`<br>*Values*: First of `milestone_status`[cite: 64]. | [cite_start]Color-coded status map (Green: Complete, Blue: In Progress, Red: Delayed) to identify construction delays instantly[cite: 64]. |
| **Bottom Layer** | **Risk Data Table** | [cite_start]`project_name`, `asset_name`, `service_contract_vendor`, `days_to_service_expiry`, `fm_manager`[cite: 64]. | [cite_start]Sorted ascending by days remaining to isolate imminent contract renewal exposures[cite: 64]. |

---

## 5. Strategic Design Decision & UX Justification
* [cite_start]**Design Decision**: **Exceptions-Only Visual Hierarchy**[cite: 67]. [cite_start]Healthy metrics and on-schedule projects use neutral slate tones[cite: 67]. [cite_start]High-contrast desaturated red alerts activate **only** when `overspent = TRUE` or `milestone_status = "Delayed"`[cite: 67].
* [cite_start]**Business Justification**: Executives do not need to spend time reviewing healthy assets[cite: 67]. [cite_start]By focusing color exclusively on anomalies, the interface highlights financial and operational risks within seconds[cite: 67].
