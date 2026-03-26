import pdfkit
from jinja2 import Template
from docx import Document


def parse_sections(text):

    sections = {
        "summary": "",
        "skills": "",
        "projects": "",
        "education": ""
    }

    current = None

    for line in text.split("\n"):

        line = line.strip()

        if not line:
            continue

        upper = line.upper()

        if "SUMMARY" in upper:
            current = "summary"
            continue

        elif "SKILLS" in upper:
            current = "skills"
            continue

        elif "PROJECT" in upper:
            current = "projects"
            continue

        elif "EDUCATION" in upper:
            current = "education"
            continue

        if current:
            sections[current] += line + " "

    return sections


def create_pdf(resume_text):

    with open("templates/resume_template.html") as f:
        template = Template(f.read())

    lines = resume_text.split("\n")

    name = lines[0]
    contact = lines[1] if len(lines) > 1 else ""

    sections = parse_sections(resume_text)

    html = template.render(
        name=name,
        contact=contact,
        summary=sections["summary"],
        skills=sections["skills"],
        projects=sections["projects"],
        education=sections["education"]
    )

    output_file = "uploads/improved_resume.pdf"

    config = pdfkit.configuration(
        wkhtmltopdf=r"C:\Program Files\wkhtmltopdf\bin\wkhtmltopdf.exe"
    )

    pdfkit.from_string(html, output_file, configuration=config)

    return output_file


def create_docx(resume_text):

    file_path = "uploads/improved_resume.docx"

    doc = Document()

    for line in resume_text.split("\n"):
        doc.add_paragraph(line)

    doc.save(file_path)

    return file_path


def create_txt(resume_text):

    file_path = "uploads/improved_resume.txt"

    with open(file_path, "w", encoding="utf-8") as f:
        f.write(resume_text)

    return file_path