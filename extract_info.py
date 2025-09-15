import fitz
import re

file_path = "unstructured_data/pdf_resume2.pdf"

pdf = fitz.open(file_path)
page_text = ""
links = []

# Extracting text from the PDF
for i in range(len(pdf)):
    page = pdf[i]
    page_text += page.get_text()

    # Extracting links from the page
    if pdf.has_links():
        for link in page.get_links():
            if link["uri"] not in links:
                links.append(link["uri"])

print(page_text)

# Phone Numbers
pattern_phone = r"(\(\d{3}\)\s?\d{3}-\d{4}|\d{3}[-\s.]?\d{3}[-\s.]?\d{4}|\d{10}|\+\d{1,3}[\s\-]?\(?\d{1,4}\)?[\s\-]?\d{1,4}[-\s]?\d{1,4})"
phone_numbers = re.findall(pattern_phone, page_text)
print("Phone Numbers:", phone_numbers)

# Email Addresses
pattern_email = r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}"
emails = re.findall(pattern_email, page_text)
print("Emails:", emails)

# **Updated LinkedIn Regex (handling possible extra dashes and numbers)**
pattern_linkedin = r"(?:https?:\/\/)?(?:www\.)?linkedin\.com\/(?:pub|in|profile|company)\/[\w.-]+(?:\/[\w.-]+)*"
linkedin_links = re.findall(pattern_linkedin, page_text)
print("LinkedIn Links:", linkedin_links)

# GitHub Links
pattern_github = r"https:\/\/(?:www\.)?github\.com\/[a-zA-Z0-9-]+(?:\/[a-zA-Z0-9&%_\./-]*)?"
github_links = re.findall(pattern_github, page_text)
print("GitHub Links:", github_links)

# General Website Links (excluding LinkedIn, GitHub)
pattern_website = r"(?:(?<![\w@])(?:https?:\/\/|www\.)[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}(?:\/[\w&%_\./-]*)?)"
websites = re.findall(pattern_website, page_text)

# Filter out LinkedIn and GitHub URLs
filtered_websites = [site for site in websites if site not in linkedin_links and site not in github_links]
print("Website Links:", filtered_websites)

# Implicit Links (such as tel: or mailto:)
filtered_links = [link for link in links if not link.startswith("mailto:") and not link.startswith("tel:")]
print("Filtered Implicit Links:", filtered_links)