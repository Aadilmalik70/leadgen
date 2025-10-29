"""
Headless B2B Lead Generation Agent
A local Python script that processes leads from CSV, researches them,
generates personalized emails using LangChain, and stores results in Supabase.

== V2 Enhancements ==
- New "Chain of Thought" prompt for higher-quality, hypothesized emails.
- Enhanced research function to scrape multiple pages (about, blog, etc.).
- Batch duplicate checking (1 query) instead of 1 query per lead.
- Parallel batch processing using asyncio.gather for speed.
"""

import os
import asyncio
import json
import pandas as pd
from dotenv import load_dotenv
from supabase import create_client, Client
from langchain_community.document_loaders import WebBaseLoader
from langchain_openai import ChatOpenAI
from langchain.prompts import PromptTemplate
from typing import Dict, List, Optional

# Configuration
CLIENT_ID_FOR_THIS_RUN = 1  # Change this to process leads for different clients
CSV_FILE_PATH = "apollo-contacts-export (4).csv"  # Update with your CSV file path
BATCH_SIZE = 5  # Number of leads to process concurrently


class LeadGenerationAgent:
    """Main agent class for processing leads and generating personalized emails."""

    def __init__(self):
        """Initialize the agent with necessary configurations and clients."""
        # Load environment variables
        load_dotenv()

        # Initialize Supabase client
        self.supabase_url = os.getenv("SUPABASE_URL")
        self.supabase_key = os.getenv("SUPABASE_SERVICE_KEY")
        self.openai_api_key = os.getenv("OPENAI_API_KEY")

        if not all([self.supabase_url, self.supabase_key, self.openai_api_key]):
            raise ValueError("Missing required environment variables. Check your .env file.")

        self.supabase: Client = create_client(self.supabase_url, self.supabase_key)

        # Initialize OpenAI client
        self.llm = ChatOpenAI(
            model="gpt-4o",
            temperature=0.7,
            openai_api_key=self.openai_api_key,
            model_kwargs={"response_format": {"type": "json_object"}}
        )

        self.client_config = None

    def fetch_client_config(self, client_id: int) -> Dict:
        """
        Fetch client configuration from Supabase.
        """
        print(f"[CONFIG] Fetching client configuration for client_id={client_id}...")

        response = self.supabase.table("clients").select("*").eq("id", client_id).execute()

        if not response.data or len(response.data) == 0:
            raise ValueError(f"Client with ID {client_id} not found in database.")

        client = response.data[0]
        print(f"✅ Client found: {client.get('name', 'Unnamed Client')}")

        return client

    def load_leads_from_csv(self, file_path: str) -> List[Dict]:
        """
        Load and clean leads from Apollo CSV export.
        """
        print(f"[CSV] Loading leads from {file_path}...")

        try:
            df = pd.read_csv(file_path)
            important_columns = [
                "First Name", "Last Name", "Title", "Company Name",
                "Website", "Email", "Industry", "# Employees",
                "Technologies", "Annual Revenue", "Person Linkedin Url",
                "Company Linkedin Url", "Seniority", "Departments"
            ]
            available_columns = [col for col in important_columns if col in df.columns]
            df_filtered = df[available_columns].copy()

            if "First Name" in df_filtered.columns and "Last Name" in df_filtered.columns:
                df_filtered["name"] = df_filtered["First Name"].fillna("") + " " + df_filtered["Last Name"].fillna("")
                df_filtered["name"] = df_filtered["name"].str.strip()
            elif "First Name" in df_filtered.columns:
                df_filtered["name"] = df_filtered["First Name"]
            else:
                df_filtered["name"] = "Unknown"

            df_filtered = df_filtered.rename(columns={
                "Title": "role",
                "Company Name": "company_name",
                "Website": "company_website",
                "Email": "email",
                "Industry": "industry",
                "# Employees": "employees",
                "Technologies": "technologies",
                "Annual Revenue": "annual_revenue",
                "Person Linkedin Url": "linkedin_url",
                "Company Linkedin Url": "company_linkedin_url",
                "Seniority": "seniority",
                "Departments": "departments"
            })

            df_filtered = df_filtered.dropna(subset=["company_website", "company_name"])
            df_filtered = df_filtered[df_filtered["company_website"].str.strip() != ""]

            final_columns = ["name", "role", "company_name", "company_website"]
            enrichment_columns = ["email", "industry", "employees", "technologies",
                                 "annual_revenue", "linkedin_url", "company_linkedin_url",
                                 "seniority", "departments"]

            for col in enrichment_columns:
                if col in df_filtered.columns:
                    final_columns.append(col)

            df_final = df_filtered[final_columns].copy()
            leads = df_final.to_dict("records")

            print(f"✅ Loaded {len(leads)} leads from CSV")
            print(f"   Available enrichment data: {', '.join([c for c in enrichment_columns if c in final_columns])}")

            return leads

        except FileNotFoundError:
            print(f"❌ Error: CSV file not found at {file_path}")
            return []
        except KeyError as e:
            print(f"❌ Error: Expected column not found in CSV. Missing: {e}")
            if 'df' in locals():
                print(f"   Available columns: {df.columns.tolist()[:10]}...")
            return []
        except Exception as e:
            print(f"❌ Error loading CSV: {str(e)}")
            return []

    # -----------------------------------------------------------------
    # ENHANCED RESEARCH FUNCTION (V2)
    # -----------------------------------------------------------------
    async def research_lead(self, lead: Dict) -> str:
        """
        Research a lead by scraping their company website, prioritizing high-value pages.
        """
        company_website = lead.get("company_website", "").strip()
        if not company_website:
            return "No research data found."

        if not company_website.startswith(("http://", "https://")):
            company_website = "https://" + company_website

        # Prioritized list of pages to check
        pages_to_try = ["/about", "/blog", "/news", "/case-studies", "/"] # Try homepage last
        
        all_research_text = ""

        for page in pages_to_try:
            url_to_scrape = company_website.rstrip('/') + page
            try:
                print(f"[RESEARCH] Scraping {url_to_scrape}...")
                
                loader = WebBaseLoader(url_to_scrape)
                loader.requests_kwargs = {'timeout': 5} # Add a 5-second timeout
                
                docs = await asyncio.to_thread(loader.load)

                if docs and len(docs) > 0:
                    full_text = docs[0].page_content
                    cleaned_text = " ".join(full_text.split())
                    
                    # Add a marker to know which page the text came from
                    all_research_text += f"\n\n--- Content from {page} ---\n\n" + cleaned_text[:1000]
                    
                    # If we got a good chunk of text, we can stop early
                    if len(all_research_text) > 2000:
                         print(f"✅ Research chunk found on {page}")
                         break # Stop searching if we have enough content
            except Exception as e:
                # Don't stop the whole process, just log the page failure
                print(f"⚠️ Research failed for {url_to_scrape}: {str(e)}")
        
        if not all_research_text:
            return "No research data found."

        research_data = all_research_text[:3000] # Give the LLM 3000 chars of context
        print(f"✅ Research completed: {len(research_data)} characters")
        return research_data

    # -----------------------------------------------------------------
    # LINKEDIN RESEARCH FUNCTION (V3)
    # -----------------------------------------------------------------
    async def research_linkedin(self, lead: Dict) -> str:
        """
        Research a lead's LinkedIn profile for high-value, timely data points.
        Focuses on: recent activity, company size, tenure, specific language used.
        """
        linkedin_url = lead.get("linkedin_url", "").strip()
        if not linkedin_url:
            return ""

        try:
            print(f"[LINKEDIN] Researching LinkedIn profile...")

            # Use WebBaseLoader with LinkedIn-friendly headers
            loader = WebBaseLoader(linkedin_url)
            loader.requests_kwargs = {
                'timeout': 8,
                'headers': {
                    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
                }
            }

            docs = await asyncio.to_thread(loader.load)

            if docs and len(docs) > 0:
                full_text = docs[0].page_content
                cleaned_text = " ".join(full_text.split())

                # Extract the most relevant parts (first 1500 chars usually has headline, about, recent activity)
                linkedin_snippet = cleaned_text[:1500]

                print(f"✅ LinkedIn data found: {len(linkedin_snippet)} characters")
                return f"\n\n--- LinkedIn Profile Data ---\n\n{linkedin_snippet}"

        except Exception as e:
            print(f"⚠️ LinkedIn research failed: {str(e)[:100]}")
            # LinkedIn blocking is common, don't fail the whole process
            return ""

        return ""

    # -----------------------------------------------------------------
    # ENHANCED EMAIL PROMPT (V2)
    # -----------------------------------------------------------------
    async def generate_email(self, client_config: Dict, lead: Dict, research_data: str) -> Dict:
        """
        Generate a personalized email using LangChain and OpenAI.
        """
        print(f"✍️ Generating email for {lead.get('name', 'Unknown')} at {lead.get('company_name', 'Unknown')}...")

        # Build enrichment context from available lead data
        enrichment_context = []
        if lead.get('industry'):
            enrichment_context.append(f"Industry: {lead['industry']}")
        if lead.get('employees'):
            enrichment_context.append(f"Company Size: {lead['employees']} employees")
        if lead.get('technologies'):
            tech_list = str(lead['technologies'])[:200]
            enrichment_context.append(f"Technologies: {tech_list}")
        if lead.get('seniority'):
            enrichment_context.append(f"Seniority: {lead['seniority']}")
        if lead.get('departments'):
            enrichment_context.append(f"Department: {lead['departments']}")

        enrichment_text = "\n- ".join(enrichment_context) if enrichment_context else "Limited data available"

        # Create sophisticated prompt with enrichment data
        prompt_template = PromptTemplate(
            input_variables=["email_persona", "value_proposition", "lead_name", "company_name", 
                             "enrichment_data", "research_data"],
            template="""You are a world-class B2B sales development expert. {email_persona}

Your goal is to write a hyper-personalized, 1-to-1 email that gets a reply.

# YOUR VALUE PROPOSITION (WHAT YOU SELL):
{value_proposition}

# PROSPECT & RESEARCH DATA:
- Prospect Name: {lead_name}
- Company Name: {company_name}
- Prospect Enrichment: {enrichment_data}
- Research Data: {research_data}

# YOUR TASK (CHAIN OF THOUGHT):

1.  **Analyze Research (PRIORITIZE SPECIFIC DATA):** Read the research data carefully. Look for:
    * **TIMELY HOOKS (BEST):** Recent posts, upcoming events, funding announcements, new hires, product launches
    * **SPECIFIC CONSTRAINTS:** Team size (e.g., "11 employees"), funding status (e.g., "bootstrapped"), growth stage
    * **INDUSTRY-SPECIFIC CHALLENGES:** Use their language, mention their specific pain points
    * **GENERIC INFO (LAST RESORT):** Only use if no specific/timely data available

    What does this company *actually* do? What is their primary business model and customer?

2.  **Hypothesize Problem:** Based on your [YOUR VALUE PROPOSITION] and the [Analyze Research] step, what is a *specific business problem* this prospect *likely* faces?
    * **DO NOT** just assume they have a "manual lead generation" problem.
    * **DO** find a specific, logical link between the SPECIFIC DATA you found and the problem.
    * **GOOD Example (Timely):** Research shows "gearing up for digital salon series next month" → Hypothesis: "You likely need to reach the right executive audience for your upcoming event."
    * **GOOD Example (Specific Constraint):** Research shows "team of 11 employees" → Hypothesis: "With a lean team, you're likely stretched thin between product development and prospecting."
    * **BAD Example (Generic):** Research shows "provides IT solutions" → Hypothesis: "You probably need help with lead generation." (Too generic!)

3.  **Write Email (If Good Fit):** If you can form a logical problem hypothesis, write a 3-paragraph email.
    * **Hook:** Start with the specific research finding.
    * **Bridge (The Hypothesis):** State your problem hypothesis clearly.
    * **Value Prop:** Briefly connect your value prop as the solution.
    * **CTA:** End with a single, low-friction question.

# CRITICAL CREDIBILITY RULES:
1.  **NO SPAM METRICS:** Never use unbelievable metrics like:
    * "save 10+ hours" / "save X hours weekly"
    * "3x reply rates" / "triple your engagement" / "boost response rates by 3x"
    * Any hard numerical promises about time/engagement/conversion

2.  **FOCUS ON PROCESS OUTCOMES:** Talk about qualitative improvements:
    * ✅ GOOD: "focus on high-impact conversations instead of manual research"
    * ✅ GOOD: "free up your team to focus on strategic work"
    * ✅ GOOD: "spend more time on what matters most"
    * ❌ BAD: "save 10 hours weekly while tripling reply rates"

3.  **KEEP IT BELIEVABLE:** Your value prop should feel like a helpful suggestion, not a miracle cure.

4.  **Output JSON:** Format your answer as a JSON object. If you cannot form a logical hypothesis (e.g., the research is just "403 error" or a cookie policy), set "is_good_fit" to false and write a generic, non-personalized email as a fallback.

# JSON OUTPUT FORMAT:
{{
  "hook": "The specific hook you identified from the research",
  "subject": "Your email subject line (e.g., 'Kognia + Top-tier clubs')",
  "body": "The complete 3-paragraph email body ending with 'Best,\\nAadil'",
  "problem_hypothesis": "The specific business problem you hypothesized",
  "is_good_fit": true
}}

Do not include any text outside the JSON object.
"""
        )

        # Format the prompt
        formatted_prompt = prompt_template.format(
            email_persona=client_config.get("email_persona", "You are a professional sales representative."),
            value_proposition=client_config.get("value_proposition", ""),
            lead_name=lead.get("name", "there"),
            company_name=lead.get("company_name", "your company"),
            enrichment_data=enrichment_text,
            research_data=research_data if research_data != "No research data found." else
                         "Limited information available. Focus on their industry and role."
        )

        try:
            # Generate email using ChatOpenAI
            response = await asyncio.to_thread(self.llm.invoke, formatted_prompt)

            # Parse JSON response
            email_data = json.loads(response.content)

            # Validate response structure
            required_keys = ["hook", "subject", "body", "is_good_fit", "problem_hypothesis"]
            if not all(key in email_data for key in required_keys):
                raise ValueError("LLM response missing required keys")

            print(f"✅ Email generated successfully")
            print(f"   Subject: {email_data['subject']}")
            
            # Log the AI's hypothesis for review
            print(f"   Hypothesis: {email_data['problem_hypothesis']}")
            
            if not email_data['is_good_fit']:
                print("   ⚠️ AI flagged this as a low-quality fit. Review email.")
                # You could add logic here to save as "draft" instead of "processed"

            return email_data

        except json.JSONDecodeError as e:
            print(f"⚠️ Error parsing LLM response as JSON: {str(e)}")
            # Return fallback email
            return {
                "hook": "Researched your company",
                "subject": f"Quick question for {lead.get('company_name', 'you')}",
                "body": f"Hi {lead.get('name', 'there')},\n\nI noticed your work at {lead.get('company_name', 'your company')} and thought you might be interested in {client_config.get('value_proposition', 'our solution')}.\n\nWould you be open to a brief conversation?\n\nBest,\nAadil",
                "problem_hypothesis": "Fallback due to JSON error",
                "is_good_fit": False
            }
        except Exception as e:
            print(f"⚠️ Error generating email: {str(e)}")
            raise

    def log_lead_and_email(self, client_id: int, lead: Dict, email: Dict, status: str = "processed") -> bool:
        """
        Log lead and generated email to Supabase.
        """
        try:
            # Helper function to sanitize values
            def sanitize_value(value):
                """Convert NaN, empty strings, and None to None for database insertion."""
                if pd.isna(value) or value == "" or value is None:
                    return None
                # Convert to string and strip whitespace
                return str(value).strip() if not isinstance(value, (int, float)) else value

            # Insert lead into leads table - start with core required fields
            lead_data = {
                "client_id": client_id,
                "name": sanitize_value(lead.get("name")),
                "role": sanitize_value(lead.get("role")),
                "company_name": sanitize_value(lead.get("company_name")),
                "company_website": sanitize_value(lead.get("company_website")),
                "status": status
            }

            # Add optional email field if it exists in the CSV
            # Based on your schema, only 'email' is available as an enrichment field
            # Other fields (industry, employees, technologies, linkedin_url, seniority, departments)
            # don't exist in your database schema
            if "email" in lead:
                email_val = sanitize_value(lead.get("email"))
                if email_val is not None:
                    lead_data["email"] = email_val

            # Insert lead into database
            lead_response = self.supabase.table("leads").insert(lead_data).execute()

            if not lead_response.data or len(lead_response.data) == 0:
                print("⚠️ Failed to insert lead")
                return False

            lead_id = lead_response.data[0]["id"]
            print(f"✅ Lead logged with ID: {lead_id}")

            # Insert email into sent_emails table (only if status is processed)
            if status == "processed" and email:
                email_data = {
                    "client_id": client_id,
                    "lead_id": lead_id,
                    "subject": email.get("subject"),
                    "body": email.get("body"),
                    "research_hook": email.get("hook")
                    # Note: problem_hypothesis and is_good_fit are not in the database schema
                    # They are only used for logging/debugging during generation
                }

                email_response = self.supabase.table("sent_emails").insert(email_data).execute()

                if email_response.data and len(email_response.data) > 0:
                    print(f"✅ Email logged with ID: {email_response.data[0]['id']}")
                else:
                    print("⚠️ Failed to insert email")
                    return False

            return True

        except Exception as e:
            print(f"❌ Error logging to database: {str(e)}")
            return False

    async def process_lead(self, lead: Dict, client_id: int, client_config: Dict):
        """
        Process a single lead: research, generate email, and log to database.
        
        Note: Duplicate check is now handled in run() before this is called.
        """
        company_name = lead.get("company_name", "Unknown")
        lead_name = lead.get("name", "Unknown")

        print(f"\n{'='*60}")
        print(f"Processing: {lead_name} at {company_name}")
        print(f"{'='*60}")

        try:
            # Step 1: Research the lead (website + LinkedIn)
            website_data = await self.research_lead(lead)
            linkedin_data = await self.research_linkedin(lead)

            # Combine research data (LinkedIn data prioritized by appearing first)
            research_data = linkedin_data + website_data if linkedin_data else website_data

            # Step 2: Generate personalized email
            email = await self.generate_email(client_config, lead, research_data)

            # Step 3: Log to database
            # Only log as "processed" if the AI thought it was a good fit
            # Otherwise, you could log as "draft_review_required"
            log_status = "processed"
            if not email.get("is_good_fit", False):
                print(f"⚠️ Flagging {lead_name} as 'draft' due to low-fit.")
                log_status = "draft_review" # Example of a new status

            success = self.log_lead_and_email(client_id, lead, email, status=log_status)

            if success:
                print(f"✅ Successfully processed {lead_name}")
            else:
                print(f"⚠️ Processed but failed to log {lead_name}")

        except Exception as e:
            print(f"❌ Error processing {lead_name}: {str(e)}")
            # Log lead with error status
            self.log_lead_and_email(client_id, lead, None, status="error")

    # -----------------------------------------------------------------
    # ENHANCED RUN METHOD (V2)
    # -----------------------------------------------------------------
    async def run(self, client_id: int, csv_file_path: str):
        """
        Main execution method: orchestrates the entire lead processing workflow.
        """
        print("\n" + "="*60)
        print("HEADLESS B2B LEAD GENERATION AGENT (V2)")
        print("="*60 + "\n")

        # Step 1: Fetch client configuration
        try:
            self.client_config = self.fetch_client_config(client_id)
        except ValueError as e:
            print(f"❌ {str(e)}")
            return

        # Step 2: Batch Duplicate Checking (V2)
        print("[DEDUPE] Fetching existing leads to prevent duplicates...")
        try:
            response = self.supabase.table("leads").select("company_website").eq("client_id", client_id).execute()
            existing_leads_set = {lead['company_website'] for lead in response.data}
            print(f"✅ Found {len(existing_leads_set)} existing leads in database.")
        except Exception as e:
            print(f"⚠️ Could not fetch existing leads: {str(e)}. Proceeding without duplicate check.")
            existing_leads_set = set()

        # Step 3: Load leads from CSV
        leads = self.load_leads_from_csv(csv_file_path)
        if not leads:
            print("❌ No leads to process. Exiting.")
            return

        # Step 4: Filter out duplicates
        leads_to_process = [lead for lead in leads if lead.get("company_website") not in existing_leads_set]
        
        if len(leads_to_process) < len(leads):
            print(f"⏭️ Skipping {len(leads) - len(leads_to_process)} duplicate leads (already in DB).")
        
        if not leads_to_process:
            print("❌ No new leads to process. Exiting.")
            return

        print(f"\n[PROCESSING] Starting to process {len(leads_to_process)} new leads in batches of {BATCH_SIZE}...\n")

        # Step 5: Process leads in parallel batches (V2)
        for i in range(0, len(leads_to_process), BATCH_SIZE):
            batch = leads_to_process[i:i + BATCH_SIZE]
            print(f"\n--- Processing Batch {i//BATCH_SIZE + 1}/{(len(leads_to_process) // BATCH_SIZE) + 1} ---")
            
            tasks = []
            for lead in batch:
                tasks.append(self.process_lead(lead, client_id, self.client_config))
            
            # Run all tasks in this batch concurrently
            await asyncio.gather(*tasks)
            
            print(f"--- Batch Complete ---")

        print("\n" + "="*60)
        print("✅ PROCESSING COMPLETE")


async def main():
    """Main entry point for the script."""
    agent = LeadGenerationAgent()
    await agent.run(CLIENT_ID_FOR_THIS_RUN, CSV_FILE_PATH)


if __name__ == "__main__":
    asyncio.run(main())