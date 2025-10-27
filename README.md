# 🚀 Headless B2B Lead Generation Agent

A local Python script that automates B2B lead generation by reading leads from a CSV file, researching them via web scraping, generating personalized AI-powered emails using LangChain and OpenAI, and storing all data in Supabase.

## ✨ Features

- **Apollo CSV Import**: Optimized for Apollo.io exports with automatic column mapping
- **Enrichment Data**: Leverages Apollo data (industry, employees, technologies, seniority)
- **Smart De-duplication**: Automatically skips leads that already exist in your database
- **Web Research**: Scrapes company websites to gather context for personalization
- **AI Email Generation**: Uses GPT-4 with enrichment + research data for hyper-personalization
- **Database Integration**: Stores all leads and generated emails in Supabase
- **Error Handling**: Robust error handling with status tracking
- **Async Processing**: Efficient async operations for faster processing

## 📋 Prerequisites

- Python 3.8 or higher
- Supabase account and project
- OpenAI API key
- CSV file with lead data

## 🛠️ Installation

### Quick Setup (Recommended)

**Windows:**
```bash
setup.bat
```

**Mac/Linux:**
```bash
chmod +x setup.sh
./setup.sh
```

This will automatically:
- Create a virtual environment
- Install all dependencies
- Set up the project structure

### Manual Setup

1. **Clone or download this repository**

2. **Create virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # Mac/Linux
   # or
   venv\Scripts\activate  # Windows
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables**
   ```bash
   cp .env.example .env
   ```

   Then edit `.env` and add your credentials:
   ```env
   SUPABASE_URL=https://your-project-id.supabase.co
   SUPABASE_SERVICE_KEY=your-service-key-here
   OPENAI_API_KEY=sk-your-openai-api-key-here
   ```

4. **Set up your Supabase database**

   Run the following SQL in your Supabase SQL Editor:

   ```sql
   -- Create clients table
   CREATE TABLE clients (
     id SERIAL PRIMARY KEY,
     name TEXT NOT NULL,
     value_proposition TEXT NOT NULL,
     email_persona TEXT NOT NULL,
     created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
   );

   -- Create leads table
   CREATE TABLE leads (
     id SERIAL PRIMARY KEY,
     client_id INTEGER REFERENCES clients(id) ON DELETE CASCADE,
     name TEXT,
     role TEXT,
     company_name TEXT NOT NULL,
     company_website TEXT NOT NULL,
     status TEXT NOT NULL DEFAULT 'new',
     created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
   );

   -- Create sent_emails table
   CREATE TABLE sent_emails (
     id SERIAL PRIMARY KEY,
     client_id INTEGER REFERENCES clients(id) ON DELETE CASCADE,
     lead_id INTEGER REFERENCES leads(id) ON DELETE CASCADE,
     subject TEXT NOT NULL,
     body TEXT NOT NULL,
     research_hook TEXT,
     created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
   );

   -- Create indexes for better performance
   CREATE INDEX idx_leads_client_id ON leads(client_id);
   CREATE INDEX idx_leads_company_website ON leads(company_website);
   CREATE INDEX idx_sent_emails_lead_id ON sent_emails(lead_id);
   ```

5. **Add a client configuration**

   Insert your first client in the Supabase table editor or via SQL:

   ```sql
   INSERT INTO clients (name, value_proposition, email_persona)
   VALUES (
     'My Company',
     'We help B2B SaaS companies automate their lead generation with AI-powered personalization, saving 10+ hours per week while increasing reply rates by 3x.',
     'You are a friendly, knowledgeable sales development representative. You write concise, personalized emails that focus on the prospect''s specific challenges. You avoid hype and focus on genuine value.'
   );
   ```

## 🚀 Usage

### 1. Prepare Your Apollo CSV Export

The agent is **optimized for Apollo.io CSV exports** and automatically extracts:

**Required Columns:**
- `First Name` + `Last Name` → Combined into name
- `Title` → Role/position
- `Company Name` → Company name
- `Website` → Company website

**Enrichment Columns (Auto-detected):**
- `Email` → Contact email
- `Industry` → Company industry
- `# Employees` → Company size
- `Technologies` → Tech stack
- `Annual Revenue` → Revenue data
- `Person Linkedin Url` → Personal LinkedIn
- `Company Linkedin Url` → Company LinkedIn
- `Seniority` → Job seniority level
- `Departments` → Functional department

The agent will automatically use any available enrichment data to make emails more personalized!

### 2. Configure the Script

Edit `local_agent.py` and set these variables at the top:
```python
CLIENT_ID_FOR_THIS_RUN = 1  # Match your client's ID in Supabase
CSV_FILE_PATH = "apollo-contacts-export (1).csv"  # Path to your CSV
```

### 3. Run the Agent

**Quick Run (Windows):**
```bash
run.bat
```

**Quick Run (Mac/Linux):**
```bash
./run.sh
```

**Manual Run:**
```bash
source venv/bin/activate  # or venv\Scripts\activate on Windows
python local_agent.py
```

## 📊 How It Works

The agent follows this workflow for each lead:

1. **Load Configuration**: Fetches client settings from Supabase
2. **Load Leads**: Reads CSV file and cleans data
3. **For Each Lead**:
   - Check if lead already exists (de-duplication)
   - Research company website (scrape ~2000 characters)
   - Generate personalized email using GPT-4
   - Save lead and email to Supabase
   - Mark status as 'processed' or 'error'

## 🎯 Customization

### Change CSV Column Mapping

Edit the `column_mapping` in `load_leads_from_csv()`:

```python
column_mapping = {
    "First Name": "name",  # Change "First Name" to your column name
    "Title": "role",
    "Company Name": "company_name",
    "Website": "company_website"
}
```

### Adjust Email Tone

Update the `email_persona` in your Supabase `clients` table to change how emails are written.

### Modify Research Depth

Change the character limit in `research_lead()`:

```python
research_data = cleaned_text[:2000]  # Adjust this number
```

### Change AI Model

Update the model in `__init__()`:

```python
self.llm = ChatOpenAI(
    model="gpt-4o",  # Change to gpt-4-turbo, gpt-3.5-turbo, etc.
    temperature=0.7,  # Adjust creativity (0.0-1.0)
    # ...
)
```

## 📁 Project Structure

```
simple-local-agent/
├── local_agent.py          # Main script
├── requirements.txt        # Python dependencies
├── .env.example           # Environment variables template
├── .env                   # Your actual credentials (gitignored)
├── README.md              # This file
└── apollo-contacts-export (1).csv  # Your leads CSV
```

## 🔍 Monitoring & Debugging

The script provides detailed console output:

- 📥 Fetching configurations
- 📂 Loading CSV data
- 🔍 Researching websites
- ✍️ Generating emails
- ✅ Success confirmations
- ⚠️ Warnings for skipped/duplicate leads
- ❌ Errors with detailed messages

## 🛡️ Error Handling

The agent handles errors gracefully:

- **Missing CSV columns**: Clear error messages
- **Website scraping failures**: Falls back to "No research data found"
- **AI generation errors**: Uses fallback email template
- **Database errors**: Logs lead with 'error' status

Leads with errors are saved with `status = 'error'` so you can review and retry them later.

## 💡 Best Practices

1. **Test with small batches first**: Process 5-10 leads initially to verify everything works
2. **Review generated emails**: Check the `sent_emails` table to ensure quality
3. **Respect rate limits**: The script includes a 1-second delay between leads
4. **Monitor costs**: Track OpenAI API usage for GPT-4 calls
5. **Clean your data**: Better CSV data = better personalization

## 🐛 Troubleshooting

### "Module not found" errors
```bash
pip install -r requirements.txt
```

### "Client with ID X not found"
Make sure you've inserted a client record in Supabase and the ID matches.

### Website scraping timeout
Some websites block scrapers. The agent will continue with "No research data found" for those leads.

### OpenAI API errors
- Check your API key is valid
- Ensure you have sufficient credits
- Verify you have access to GPT-4 (may require payment)

## 📈 Future Enhancements

Potential improvements you could add:

- [ ] Email sending functionality (SMTP integration)
- [ ] Retry mechanism for failed leads
- [ ] Web UI for monitoring progress
- [ ] Multiple data sources beyond CSV
- [ ] A/B testing different email templates
- [ ] LinkedIn profile research
- [ ] Webhook notifications when processing completes

## 📝 License

This is a personal/educational project. Use responsibly and in compliance with:
- OpenAI's Terms of Service
- Website scraping policies (robots.txt)
- Anti-spam regulations (CAN-SPAM, GDPR)

## 🤝 Contributing

This is a single-file educational project. Feel free to fork and customize for your needs!

## ⚠️ Disclaimer

This tool is for legitimate B2B outreach only. Always:
- Provide opt-out mechanisms
- Respect do-not-contact lists
- Follow local email marketing regulations
- Only contact businesses, not consumers
- Be transparent about your AI usage

---

**Happy lead generating! 🎉**
