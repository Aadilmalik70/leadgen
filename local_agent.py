"""
Headless B2B Lead Generation Agent
A local Python script that processes leads from CSV, researches them,
generates personalized emails using LangChain, and stores results in Supabase.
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
CSV_FILE_PATH = "apollo-contacts-export (2).csv"  # Update with your CSV file path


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

        Args:
            client_id: The ID of the client to fetch

        Returns:
            Dictionary containing client configuration

        Raises:
            ValueError: If client not found
        """
        print(f"📥 Fetching client configuration for client_id={client_id}...")

        response = self.supabase.table("clients").select("*").eq("id", client_id).execute()

        if not response.data or len(response.data) == 0:
            raise ValueError(f"Client with ID {client_id} not found in database.")

        client = response.data[0]
        print(f"✅ Client found: {client.get('name', 'Unnamed Client')}")

        return client

    def load_leads_from_csv(self, file_path: str) -> List[Dict]:
        """
        Load and clean leads from Apollo CSV export.

        Args:
            file_path: Path to the CSV file

        Returns:
            List of lead dictionaries with enriched data
        """
        print(f"📂 Loading leads from {file_path}...")

        try:
            # Read CSV file
            df = pd.read_csv(file_path)

            # Select important columns from Apollo export
            important_columns = [
                "First Name", "Last Name", "Title", "Company Name",
                "Website", "Email", "Industry", "# Employees",
                "Technologies", "Annual Revenue", "Person Linkedin Url",
                "Company Linkedin Url", "Seniority", "Departments"
            ]

            # Filter to only existing columns
            available_columns = [col for col in important_columns if col in df.columns]
            df_filtered = df[available_columns].copy()

            # Combine First Name and Last Name into single name field
            if "First Name" in df_filtered.columns and "Last Name" in df_filtered.columns:
                df_filtered["name"] = df_filtered["First Name"].fillna("") + " " + df_filtered["Last Name"].fillna("")
                df_filtered["name"] = df_filtered["name"].str.strip()
            elif "First Name" in df_filtered.columns:
                df_filtered["name"] = df_filtered["First Name"]
            else:
                df_filtered["name"] = "Unknown"

            # Map columns to our database schema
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

            # Clean data: remove rows with missing critical fields
            df_filtered = df_filtered.dropna(subset=["company_website", "company_name"])

            # Remove rows where website is empty string
            df_filtered = df_filtered[df_filtered["company_website"].str.strip() != ""]

            # Select final columns for processing
            final_columns = ["name", "role", "company_name", "company_website"]

            # Add optional enrichment columns if available
            enrichment_columns = ["email", "industry", "employees", "technologies",
                                 "annual_revenue", "linkedin_url", "company_linkedin_url",
                                 "seniority", "departments"]

            for col in enrichment_columns:
                if col in df_filtered.columns:
                    final_columns.append(col)

            df_final = df_filtered[final_columns].copy()

            # Convert to list of dictionaries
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

    def is_duplicate_lead(self, company_website: str, client_id: int) -> bool:
        """
        Check if a lead already exists in the database.

        Args:
            company_website: The company website to check
            client_id: The client ID to check against

        Returns:
            True if duplicate exists, False otherwise
        """
        try:
            response = self.supabase.table("leads").select("id").eq(
                "company_website", company_website
            ).eq("client_id", client_id).execute()

            return len(response.data) > 0

        except Exception as e:
            print(f"⚠️ Error checking for duplicate: {str(e)}")
            return False

    async def research_lead(self, lead: Dict) -> str:
        """
        Research a lead by scraping their company website.

        Args:
            lead: Dictionary containing lead information

        Returns:
            Scraped text content (first ~2000 characters)
        """
        company_website = lead.get("company_website", "").strip()

        if not company_website:
            return "No research data found."

        # Ensure URL has protocol
        if not company_website.startswith(("http://", "https://")):
            company_website = "https://" + company_website

        try:
            print(f"🔍 Researching {company_website}...")

            # Use WebBaseLoader to scrape the website
            loader = WebBaseLoader(company_website)
            docs = await asyncio.to_thread(loader.load)

            if docs and len(docs) > 0:
                # Extract text content
                full_text = docs[0].page_content

                # Clean and truncate to ~2000 characters
                cleaned_text = " ".join(full_text.split())
                research_data = cleaned_text[:2000]

                print(f"✅ Research completed: {len(research_data)} characters")
                return research_data
            else:
                return "No research data found."

        except Exception as e:
            print(f"⚠️ Research failed for {company_website}: {str(e)}")
            return "No research data found."

    async def generate_email(self, client_config: Dict, lead: Dict, research_data: str) -> Dict:
        """
        Generate a personalized email using LangChain and OpenAI.

        Args:
            client_config: Client configuration including value proposition and persona
            lead: Lead information with enrichment data
            research_data: Researched data about the lead's company

        Returns:
            Dictionary with keys: hook, subject, body
        """
        print(f"✍️ Generating email for {lead.get('name', 'Unknown')} at {lead.get('company_name', 'Unknown')}...")

        # Build enrichment context from available lead data
        enrichment_context = []
        if lead.get('industry'):
            enrichment_context.append(f"Industry: {lead['industry']}")
        if lead.get('employees'):
            enrichment_context.append(f"Company Size: {lead['employees']} employees")
        if lead.get('technologies'):
            tech_list = str(lead['technologies'])[:200]  # Truncate if too long
            enrichment_context.append(f"Technologies: {tech_list}")
        if lead.get('seniority'):
            enrichment_context.append(f"Seniority: {lead['seniority']}")
        if lead.get('departments'):
            enrichment_context.append(f"Department: {lead['departments']}")

        enrichment_text = "\n- ".join(enrichment_context) if enrichment_context else "Limited data available"

        # Create sophisticated prompt with enrichment data
        prompt_template = PromptTemplate(
            input_variables=["email_persona", "value_proposition", "lead_name", "lead_role",
                           "company_name", "enrichment_data", "research_data"],
            template="""You are a B2B sales expert. {email_persona}

Your task is to write a highly personalized cold email based on the following information:

LEAD DETAILS:
- Name: {lead_name}
- Role: {lead_role}
- Company: {company_name}

ENRICHMENT DATA FROM APOLLO:
- {enrichment_data}

COMPANY RESEARCH (from website):
{research_data}

YOUR VALUE PROPOSITION:
{value_proposition}

INSTRUCTIONS:
1. Review ALL the data (enrichment + research) and identify ONE specific, interesting hook
   (e.g., technologies they use, industry challenges, company size implications, their role/seniority)
2. Write a 3-paragraph email:
   - Paragraph 1: Start with the personalized hook. Be specific and show you've done your homework.
   - Paragraph 2: Smoothly connect that hook to how your value proposition can help them.
   - Paragraph 3: End with a simple, low-pressure call-to-action.
3. Keep it conversational, professional, and under 150 words total.
4. Write a compelling subject line (under 50 characters).
5. SIGN THE EMAIL: End with "Best,\nAadil" - Use ONLY this name, NO placeholders like [Your Name]

CRITICAL RULES - NEVER USE ANY PLACEHOLDERS:
- FORBIDDEN: [Your Name], [Your Company], [Your Company Name], [Our Company], [your company], [our company], [Company Name], [company name]
- FORBIDDEN: [Your Email], [Contact Info], [Your Contact Information]
- FORBIDDEN: Any text in square brackets [like this]
- ALWAYS use the actual sender name: "Aadil" (never placeholders)
- ALWAYS use the actual company name: "SERP Strategists" (never placeholders)
- ALWAYS sign emails with "Best,\nAadil" (the actual sender's name)
- The email body must be COMPLETE and ready to send with NO placeholders anywhere
- You must respond with valid JSON in this exact format:
{{
  "hook": "The specific hook you identified from the research",
  "subject": "Your email subject line",
  "body": "The complete 3-paragraph email body ending with 'Best,\\nAadil'"
}}

Do not include any text outside the JSON object."""
        )

        # Format the prompt
        formatted_prompt = prompt_template.format(
            email_persona=client_config.get("email_persona", "You are a professional sales representative."),
            value_proposition=client_config.get("value_proposition", ""),
            lead_name=lead.get("name", "there"),
            lead_role=lead.get("role", "team member"),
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
            required_keys = ["hook", "subject", "body"]
            if not all(key in email_data for key in required_keys):
                raise ValueError("LLM response missing required keys")

            print(f"✅ Email generated successfully")
            print(f"   Subject: {email_data['subject']}")

            return email_data

        except json.JSONDecodeError as e:
            print(f"⚠️ Error parsing LLM response as JSON: {str(e)}")
            # Return fallback email
            return {
                "hook": "Researched your company",
                "subject": f"Quick question for {lead.get('company_name', 'you')}",
                "body": f"Hi {lead.get('name', 'there')},\n\nI noticed your work at {lead.get('company_name', 'your company')} and thought you might be interested in {client_config.get('value_proposition', 'our solution')}.\n\nWould you be open to a brief conversation?\n\nBest regards"
            }
        except Exception as e:
            print(f"⚠️ Error generating email: {str(e)}")
            raise

    def log_lead_and_email(self, client_id: int, lead: Dict, email: Dict, status: str = "processed") -> bool:
        """
        Log lead and generated email to Supabase.

        Args:
            client_id: The client ID
            lead: Lead information
            email: Generated email data
            status: Lead processing status

        Returns:
            True if successful, False otherwise
        """
        try:
            # Insert lead into leads table
            lead_data = {
                "client_id": client_id,
                "name": lead.get("name"),
                "role": lead.get("role"),
                "company_name": lead.get("company_name"),
                "company_website": lead.get("company_website"),
                "status": status
            }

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

        Args:
            lead: Lead information
            client_id: The client ID
            client_config: Client configuration
        """
        company_name = lead.get("company_name", "Unknown")
        lead_name = lead.get("name", "Unknown")

        print(f"\n{'='*60}")
        print(f"Processing: {lead_name} at {company_name}")
        print(f"{'='*60}")

        try:
            # Check for duplicates
            if self.is_duplicate_lead(lead.get("company_website"), client_id):
                print(f"⏭️ Skipping duplicate lead: {company_name}")
                return

            # Research the lead
            research_data = await self.research_lead(lead)

            # Generate personalized email
            email = await self.generate_email(client_config, lead, research_data)

            # Log to database
            success = self.log_lead_and_email(client_id, lead, email, status="processed")

            if success:
                print(f"✅ Successfully processed {lead_name}")
            else:
                print(f"⚠️ Processed but failed to log {lead_name}")

        except Exception as e:
            print(f"❌ Error processing {lead_name}: {str(e)}")
            # Log lead with error status
            self.log_lead_and_email(client_id, lead, None, status="error")

    async def run(self, client_id: int, csv_file_path: str):
        """
        Main execution method: orchestrates the entire lead processing workflow.

        Args:
            client_id: The client ID to process leads for
            csv_file_path: Path to the CSV file containing leads
        """
        print("\n" + "="*60)
        print("🚀 HEADLESS B2B LEAD GENERATION AGENT")
        print("="*60 + "\n")

        # Step 1: Fetch client configuration
        try:
            self.client_config = self.fetch_client_config(client_id)
        except ValueError as e:
            print(f"❌ {str(e)}")
            return

        # Step 2: Load leads from CSV
        leads = self.load_leads_from_csv(csv_file_path)

        if not leads:
            print("❌ No leads to process. Exiting.")
            return

        print(f"\n📊 Starting to process {len(leads)} leads...\n")

        # Step 3: Process each lead
        for idx, lead in enumerate(leads, 1):
            print(f"\n[Lead {idx}/{len(leads)}]")
            await self.process_lead(lead, client_id, self.client_config)

            # Add a small delay to avoid rate limiting
            await asyncio.sleep(1)

        print("\n" + "="*60)
        print("✅ PROCESSING COMPLETE")
        print("="*60 + "\n")


async def main():
    """Main entry point for the script."""
    agent = LeadGenerationAgent()
    await agent.run(CLIENT_ID_FOR_THIS_RUN, CSV_FILE_PATH)


if __name__ == "__main__":
    asyncio.run(main())
