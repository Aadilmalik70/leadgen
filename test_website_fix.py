"""
Test that the website extraction fallback logic works correctly.
"""
import pandas as pd

def test_fallback():
    # Load CSV
    df = pd.read_csv('apollo-contacts-export (1).csv')
    lead = df.iloc[0].to_dict()

    # Test the fallback logic (same as in the code)
    company_website = (
        lead.get('company_website') or
        lead.get('Company Website') or
        lead.get('website') or
        lead.get('Website') or
        lead.get('Company_Website') or
        lead.get('website_url') or
        ''
    )

    print('\n' + '='*70)
    print('TESTING WEBSITE EXTRACTION FALLBACK LOGIC')
    print('='*70 + '\n')

    print(f'Lead company: {lead.get("Company Name")}')
    print(f'Lead name: {lead.get("First Name")} {lead.get("Last Name")}')
    print()

    # Check which columns exist
    print('Available columns in lead:')
    website_related = [k for k in lead.keys() if 'website' in k.lower() or 'url' in k.lower()]
    for col in website_related:
        print(f'  - {col}: {lead.get(col)}')
    print()

    print(f'Extracted website using fallback: {company_website}')
    print()

    if company_website and company_website != 'nan':
        print('[SUCCESS] Fallback logic correctly extracted website!')
        print(f'   Website: {company_website}')
    else:
        print('[FAILED] Could not extract website')

    print('\n' + '='*70)

    # Test with a few more leads
    print('\nTesting with first 5 leads:')
    print('-'*70)
    for i in range(min(5, len(df))):
        lead = df.iloc[i].to_dict()
        company_website = (
            lead.get('company_website') or
            lead.get('Company Website') or
            lead.get('website') or
            lead.get('Website') or
            lead.get('Company_Website') or
            lead.get('website_url') or
            ''
        )
        company_name = lead.get('Company Name', 'Unknown')
        status = '[OK]' if company_website and company_website != 'nan' else '[NO WEBSITE]'
        print(f'{status} {company_name}: {company_website}')

if __name__ == '__main__':
    try:
        test_fallback()
    except Exception as e:
        print(f'[ERROR] {str(e)}')
        import traceback
        traceback.print_exc()
