import os
import logging
import datetime
import pandas as pd

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)
logger = logging.getLogger("TamasukPipeline")

DATA_DIR = "." 
PORTFOLIO_FILE = os.path.join(DATA_DIR, "tamasuk_project_portfolio.csv")
FINANCE_FILE = os.path.join(DATA_DIR, "dept_finance.csv")
PROJECTS_FILE = os.path.join(DATA_DIR, "dept_projects.csv")
FM_FILE = os.path.join(DATA_DIR, "dept_fm.csv")
OUTPUT_FILE = os.path.join(DATA_DIR, "tamasuk_consolidated_report.csv")


def load_and_validate_data():
    """Loads all source CSV datasets and performs defensive validations."""
    logger.info("Initializing Data Ingestion Layer...")
    
    try:
        df_portfolio = pd.read_csv(PORTFOLIO_FILE)
        df_finance = pd.read_csv(FINANCE_FILE)
        df_projects = pd.read_csv(PROJECTS_FILE)
        df_fm = pd.read_csv(FM_FILE)
    except FileNotFoundError as e:
        logger.error(f"Critical Ingestion Error: Source file missing -> {e}")
        raise

    print("\n" + "="*60)
    print("           DATA PIPELINE ACCURACY & VALIDATION REPORT        ")
    print("="*60)

    key_columns = {
        "Portfolio": (df_portfolio, ["project_id", "project_name", "sector", "stage"]),
        "Finance": (df_finance, ["project_id", "report_month", "budget_myr", "actual_spend_myr"]),
        "Projects": (df_projects, ["project_id", "milestone_name", "milestone_status"]),
        "Facility Management": (df_fm, ["project_id", "asset_id", "service_contract_expiry"])
    }
    
    has_validation_errors = False
    print("\n[STEP 1] Structural Integrity Check (Missing Values):")
    for name, (df, cols) in key_columns.items():
        missing_counts = df[cols].isnull().sum()
        total_missing = missing_counts.sum()
        if total_missing > 0:
            print(f"  ⚠️  {name}: Found missing values across critical schema fields:")
            for col, count in missing_counts.items():
                if count > 0:
                    print(f"     - Column '{col}': {count} missing records detected.")
            has_validation_errors = True
        else:
            print(f"  ✅ {name}: Operational schema fully intact. Zero missing entries.")

    print("\n[STEP 2] Referential Integrity Check (Orphaned IDs):")
    master_ids = set(df_portfolio["project_id"].unique())
    dept_datasets = {
        "Finance": df_finance,
        "Projects": df_projects,
        "FM": df_fm
    }
    
    for name, df in dept_datasets.items():
        dept_ids = set(df["project_id"].dropna().unique())
        orphans = dept_ids - master_ids
        if orphans:
            print(f"  ❌ {name} Department: Outlier Warning! The following Project IDs do not exist in Master Portfolio: {orphans}")
            has_validation_errors = True
        else:
            print(f"  ✅ {name} Department: Master Portfolio foreign key alignment validated.")

    print("\n" + "="*60 + "\n")
    return df_portfolio, df_finance, df_projects, df_fm


def transform_and_consolidate(df_portfolio, df_finance, df_projects, df_fm):
    """Transforms date formats, applies business rules, and normalizes output."""
    logger.info("Executing Pipeline Transformation and Feature Engineering Layers...")
    
    date_conversions = [
        (df_portfolio, ["financial_close_date"]),
        (df_finance, ["report_month"]),
        (df_projects, ["planned_date", "actual_date"]),
        (df_fm, ["service_contract_start", "service_contract_expiry"])
    ]
    
    for df, cols in date_conversions:
        for col in cols:
            if col in df.columns:
                df[col] = pd.to_datetime(df[col]).dt.strftime('%Y-%m-%d')

    df_finance["variance_myr"] = df_finance["actual_spend_myr"] - df_finance["budget_myr"]
    df_finance["overspent"] = df_finance["variance_myr"] > 0

    pipeline_anchor_date = datetime.date(2026, 7, 6)
    expiry_parsed = pd.to_datetime(df_fm["service_contract_expiry"]).dt.date
    df_fm["days_to_service_expiry"] = expiry_parsed.apply(lambda x: (x - pipeline_anchor_date).days if pd.notnull(x) else None)

    logger.info("Executing Master Consolidation Strategy...")
    consolidated_df = df_portfolio.merge(df_finance, on="project_id", how="left")
    consolidated_df = consolidated_df.merge(df_projects, on="project_id", how="left")
    consolidated_df = consolidated_df.merge(df_fm, on="project_id", how="left")
    
    consolidated_df.to_csv(OUTPUT_FILE, index=False)
    logger.info(f"Consolidated pipeline file safely exported to: {OUTPUT_FILE}")
    
    return df_finance, df_projects, df_fm


def execute_flag_and_alert_logic(df_finance, df_projects, df_fm):
    """Generates automated structural action items for early executive risk triage."""
    print("\n" + "="*60)
    print("                9:00 AM PORTFOLIO ALERT SUMMARY             ")
    print("="*60)

    print("\n🚨 [FINANCIAL RISK] Capital Expenditures Exceeding Approved Budget:")
    overspent_items = df_finance[df_finance["overspent"] == True]
    if not overspent_items.empty:
        for _, row in overspent_items.iterrows():
            print(f"  • Project {row['project_id']} ({row['cost_category']}): Overspent by RM {row['variance_myr']:,} | Approved By: {row['approved_by']}")
    else:
        print("  ✅ All running tasks operating within acceptable safe bounds.")

    print("\n⏳ [FM OPERATIONS RISK] Service Contracts Expiring Inside 60-Day Window:")
    expiring_contracts = df_fm[df_fm["days_to_service_expiry"] <= 60]
    if not expiring_contracts.empty:
        for _, row in expiring_contracts.iterrows():
            print(f"  • Project {row['project_id']} -> Asset {row['asset_id']} ({row['asset_name']}) expires in {row['days_to_service_expiry']} days! | Vendor: {row['service_contract_vendor']} | Owner: {row['fm_manager']}")
    else:
        print("  ✅ Zero near-term operational contract gaps found.")

    print("\n🚧 [CONSTRUCTION RISK] Engineering Milestones Currently Flagged Delayed:")
    delayed_milestones = df_projects[df_projects["milestone_status"].str.upper() == "DELAYED"]
    if not delayed_milestones.empty:
        for _, row in delayed_milestones.iterrows():
            print(f"  • Project {row['project_id']} -> Milestone '{row['milestone_name']}' is DELAYED | Contractor: {row['contractor']} | Target Date: {row['planned_date']}")
    else:
        print("  ✅ Clear milestone progression across the engineering pipeline.")
    print("\n" + "="*60 + "\n")


if __name__ == "__main__":
    p_master, p_fin, p_proj, p_fm = load_and_validate_data()
    t_fin, t_proj, t_fm = transform_and_consolidate(p_master, p_fin, p_proj, p_fm)
    execute_flag_and_alert_logic(t_fin, t_proj, t_fm)