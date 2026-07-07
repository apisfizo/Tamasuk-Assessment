"""
Tamasuk Portfolio Executive AI Agent Framework
Author: Proactive AI Engineer Candidate
"""

import sys
import os
import pandas as pd

class TamasukAIAgent:
    def __init__(self, data_path="../data/tamasuk_consolidated_report.csv"):
        self.data_path = data_path
        self.df = None
        self._bootstrap_dataset()

    def _bootstrap_dataset(self):
        """Loads dataset with fallback options if pipeline output isn't generated yet."""
        if os.path.exists(self.data_path):
            self.df = pd.read_csv(self.data_path)
        elif os.path.exists("tamasuk_consolidated_report.csv"):
            self.df = pd.read_csv("tamasuk_consolidated_report.csv")
        else:
            # Emergency automated fallback structure for local unit testing
            if os.path.exists("../data/tamasuk_project_portfolio.csv"):
                base_dir = "../data/"
            else:
                base_dir = ""
                
            portfolio = pd.read_csv(os.path.join(base_dir, "tamasuk_project_portfolio.csv"))
            finance = pd.read_csv(os.path.join(base_dir, "dept_finance.csv"))
            projects = pd.read_csv(os.path.join(base_dir, "dept_projects.csv"))
            fm = pd.read_csv(os.path.join(base_dir, "dept_fm.csv"))
            
            finance["variance_myr"] = finance["actual_spend_myr"] - finance["budget_myr"]
            finance["overspent"] = finance["variance_myr"] > 0
            
            self.df = portfolio.merge(finance, on="project_id", how="left")
            self.df = self.df.merge(projects, on="project_id", how="left")
            self.df = self.df.merge(fm, on="project_id", how="left")

    def generate_morning_briefing(self):
        """Generates the 9:00 AM push summary tracking system anomalies."""
        print("\n" + "═"*70)
        print("💡 SENTINEL EXECUTIVE BRIEFING ENGINE — GENERATING AUTOMATED REPORT")
        print("═"*70)
        
        # 1. Budget Exception Analysis
        overspent = self.df[self.df["overspent"] == True][["project_name", "variance_myr", "cost_category"]].drop_duplicates()
        # 2. Schedule Milestone Bottleneck Evaluation
        delayed = self.df[self.df["milestone_status"].str.upper() == "DELAYED"][["project_name", "milestone_name", "contractor"]].drop_duplicates()
        # 3. Contract Horizon Asset Management Expiries
        if "days_to_service_expiry" in self.df.columns:
            contracts = self.df[self.df["days_to_service_expiry"] <= 60][["project_name", "asset_name", "service_contract_vendor", "days_to_service_expiry"]].drop_duplicates()
        else:
            contracts = pd.DataFrame()

        briefing_content = (
            "Good morning. Here is the operational summary of exceptions across the portfolio "
            "for your review ahead of the 9:00 AM executive meeting:\n\n"
        )
        
        briefing_content += " FINANCIAL CAPEX CRITICAL VARIANCES:\n"
        if not overspent.empty:
            for _, row in overspent.iterrows():
                briefing_content += f"  - Project '{row['project_name']}' is over budget by RM {row['variance_myr']:,} within category '{row['cost_category']}'.\n"
        else:
            briefing_content += "  - All running projects currently operating within baseline parameters.\n"

        briefing_content += "\n🚧 ENGINEERING MILESTONE CONSTRAINTS:\n"
        if not delayed.empty:
            for _, row in delayed.iterrows():
                briefing_content += f"  - Project '{row['project_name']}' is experiencing delays on milestone '{row['milestone_name']}' via contractor '{row['contractor']}'.\n"
        else:
            briefing_content += "  - Engineering pipelines maintaining planned lifecycle speed.\n"

        briefing_content += "\n⏳ SERVICE RENEWAL EXPOSURES (60-DAY WINDOW):\n"
        if not contracts.empty:
            for _, row in contracts.iterrows():
                briefing_content += f"  - Project '{row['project_name']}' asset '{row['asset_name']}' expires in {int(row['days_to_service_expiry'])} days. Vendor: {row['service_contract_vendor']}.\n"
        else:
            briefing_content += "  - Zero pending contractual gaps detected across current assets.\n"
            
        print(briefing_content)
        print("═"*70 + "\n")

    def query_tool_equity_by_sector(self, sector_name):
        """Deterministic mathematical execution engine tracking Sector Financial Risk."""
        subset = self.df[self.df["sector"].str.lower() == sector_name.lower()]
        if subset.empty:
            return f"No active assets registered within sector tracking system for '{sector_name}'."
        
        unique_projects = subset[["project_id", "tamasuk_equity_myr"]].drop_duplicates()
        total_exposure = unique_projects["tamasuk_equity_myr"].sum()
        count = len(unique_projects)
        return f"Tamasuk maintains {count} active asset investments within '{sector_name}', resulting in a total equity exposure of RM {total_exposure:,}."

    def query_tool_projects_by_coinvestor(self, investor_name):
        """Deterministic evaluation tracker assessing Partner Concentration Limits."""
        subset = self.df[self.df["co_investor"].str.lower().str.contains(investor_name.lower(), na=False)]
        if subset.empty:
            return f"No records indicating investment partnerships linked to target query search '{investor_name}'."
        
        unique_names = subset["project_name"].unique()
        return f"Found {len(unique_names)} active co-investment assets linked with '{investor_name}': {', '.join([f'[{p}]' for p in unique_names])}."

    def handle_user_query(self, user_text):
        """Route input through semantic validation to select the correct execution engine."""
        cleaned_text = user_text.lower()
        print(f"User Request Semantic Input: \"{user_text}\"")
        print("Resulting Agent Response:")
        
        if "equity" in cleaned_text or "exposure" in cleaned_text:
            for sector in ["energy", "transportation", "infrastructure", "centre", "utilities"]:
                if sector in cleaned_text:
                    target_sector = "Sustainable Energy" if sector == "energy" else \
                                    "Transportation" if sector == "transportation" else \
                                    "Social Infrastructure" if sector == "infrastructure" else \
                                    "Data Centre" if sector == "centre" else "Utilities"
                    print(f"  🤖 -> {self.query_tool_equity_by_sector(target_sector)}")
                    return
            print("  🤖 -> Sector not recognized. Please query fields like Energy, Utilities, Transportation, Infrastructure, or Data Centre.")
            
        elif "co-investor" in cleaned_text or "partner" in cleaned_text or "investor" in cleaned_text:
            for investor in ["acwa", "masdar", "ijm", "microsoft"]:
                if investor in cleaned_text:
                    target_inv = "ACWA Power" if investor == "acwa" else \
                                 "Masdar" if investor == "masdar" else \
                                 "IJM Corporation" if investor == "ijm" else "Microsoft"
                    print(f"  🤖 -> {self.query_tool_projects_by_coinvestor(target_inv)}")
                    return
            print("  🤖 -> Strategic partner name profile could not be inferred from the query.")
        else:
            print("  🤖 -> I can help track active financial metric parameters. Please ask about sector equity exposure or project partner statuses.")


def main():
    agent = TamasukAIAgent()
    
    # Task 1: Generate morning automated push briefing report
    agent.generate_morning_briefing()
    
    # Task 2: Run verification test samples to demonstrate immediate functionality
    print("💡 RUNNING INITIAL DEMO VERIFICATION SAMPLES")
    print("-" * 70)
    agent.handle_user_query("What is our total equity exposure in energy?")
    print("-" * 70)
    agent.handle_user_query("Which projects have a co-investor from ACWA?")
    print("═"*70)
    
    # Task 3: Live Interactive Terminal Loop
    print("\n💬 SENTINEL LIVE INTERACTIVE INTERFACE INITIALIZED")
    print("Type your portfolio questions below (or type 'exit' or 'quit' to close).")
    print("-" * 70)
    
    while True:
        try:
            user_input = input("\n🧑‍💼 Executive Query: ")
            if user_input.strip().lower() in ['exit', 'quit']:
                print("👋 Closing Sentinel Executive Interface. Have a great day!")
                break
            if not user_input.strip():
                continue
            print("-" * 70)
            agent.handle_user_query(user_input)
            print("-" * 70)
        except (KeyboardInterrupt, EOFError):
            print("\n👋 Interface terminated safely.")
            break

if __name__ == "__main__":
    main()