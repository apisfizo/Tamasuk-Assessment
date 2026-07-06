
-- ----------------------------------------------------------------------------
-- (Q1) Active Construction Projects
-- Purpose: List all projects currently in the Construction stage, sorted by value.
-- Business Context: Provides visibility into highest-value capital expenditure risk.
-- ----------------------------------------------------------------------------

SELECT 
    project_name, 
    sector, 
    total_project_value_myr, 
    tamasuk_equity_pct, 
    COALESCE(co_investor, 'Standalone Project') AS co_investor
FROM 
    projects
WHERE 
    LOWER(stage) = 'construction' 
ORDER BY 
    total_project_value_myr DESC;


-- ----------------------------------------------------------------------------
-- (Q2) Equity Exposure by Sector
-- Purpose: Summarize Tamasuk's active financial risk across sectors.
-- Scope: Restructured exclusively to 'Construction' or 'FM Operations' stages.
-- ----------------------------------------------------------------------------

SELECT 
    sector, 
    COUNT(project_id) AS number_of_projects, 
    SUM(tamasuk_equity_myr) AS total_equity_value
FROM 
    projects
WHERE 
    stage IN ('Construction', 'FM Operations')
GROUP BY 
    sector
ORDER BY 
    total_equity_value DESC;


-- ----------------------------------------------------------------------------
-- (Q3) Data Model Design 
-- ----------------------------------------------------------------------------
/*
1. Central Fact Table & Grain:
   - Central Fact Table: `Fact_Project_Monthly_Snapshot`
   - Grain: One row = One project per reporting month. This allows uniform 
     joining of varying dimensional source grains (milestones, monthly spend, 
     and facility assets) into an aligned time-series snapshot.

2. Dimension Tables & Primary Attributes:
   - `Dim_Project`: project_id (PK), project_name, sector, co_investor, target_irr_pct
   - `Dim_Stage`: stage_id (PK), stage_name (Bid, Financial Close, Construction, FM)
   - `Dim_Date`: date_sid (PK), calendar_date, year, quarter, month, month_name
   - `Dim_Construction_Milestone`: milestone_id (PK), milestone_name, contractor
   - `Dim_FM_Asset`: asset_id (PK), asset_name, asset_type, fm_manager, service_contract_vendor

3. Mapping Source Files to the Star Schema Model:
   - `tamasuk_project_portfolio.csv`: Populates master lookup data inside `Dim_Project`.
   - `dept_finance.csv`: Maps numeric metrics directly into rows inside `Fact_Project_Monthly_Snapshot`.
   - `dept_projects.csv`: Tracks completion details. Linked via a degenerate fact table mapping or a 
     bridge relationship to capture rolling progress status markers.
   - `dept_fm.csv`: Connected directly to asset attributes, creating structural metrics 
     linked to operational cost calculations.

4. Slowly Changing Dimension (SCD) Strategy:
   - Identified Attribute: `stage` within `Dim_Project` (e.g., transition from Construction to FM).
   - Handling Strategy: Implement **SCD Type 2**.
   - Justification: Infrastructure assets change stages slowly over years. Using historical attributes 
     (such as `valid_from_date`, `valid_to_date`, and `is_current_flag`) guarantees financial 
     auditing precision. This ensures past financial performance figures remain linked to the historical 
     stage the asset was in during that reporting period.
   - Fabric Optimization: Delta Parquet tables inside Fabric's Lakehouse natively support MERGE operations, 
     making SCD Type 2 lookups highly performant.
*/


-- ----------------------------------------------------------------------------
-- (Q4) Business Thinking (CFO Dashboard Paradigm)
-- ----------------------------------------------------------------------------
/*
1. Three Critical Executive Metrics:
   - Metric A: Budget Variance Percentage (Formulated as: Variance / Total Budget).
     Why: Immediately flags cost overruns across active projects, isolating operational leaks.
   - Metric B: Milestone Delay Index (Formulated as: Delayed Milestones / Total Milestones).
     Why: Serves as an early indicator of timeline risk during Construction, directly affecting the 
     Target IRR if the project commercial operation date slips.
   - Metric C: Near-Term Contract Renewal Risk (Formulated as: Count of FM contracts expiring <= 60 Days).
     Why: Focuses on business continuity during FM Operations to prevent asset downtime or penalties.

2. Power BI Data Filtering Structure:
   - Maintain a strictly clean Star Schema inside Power BI. Avoid a single flat table merge to prevent 
     performance degradation and cross-join calculation traps.
   - Ensure `Dim_Project` maps relationships outwards via a clear 1-to-Many single-direction filter 
     to the Fact table. Slicers for 'Sector', 'Stage', and 'Co-Investor' pull from the clean dimension, 
     cascading filter context accurately without performance issues.

3. Data Quality Risk & Enterprise Mitigation:
   - Identified Risk: Manual human input discrepancies from multiple departments using distributed Excel 
     sheets on SharePoint (e.g., misspelled project IDs, invalid or blank target completion dates).
   - Mitigation: Implement an automated programmatic schema validation layer (e.g., Pandera/Pydantic) 
     integrated within our data ingestion pipeline. Any record violating structural invariants is auto-quarantined 
     into an error delta lake table, firing an automated notification back to the source department to fix it at source.
*/