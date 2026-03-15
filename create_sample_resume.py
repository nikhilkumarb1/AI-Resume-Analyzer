from docx import Document

def create_sample_resume():
    doc = Document()
    
    # Title
    doc.add_heading('John Doe', 0)
    
    # Contact Info
    doc.add_paragraph('john.doe@email.com | (555) 123-4567 | github.com/johndoe | linkedin.com/in/johndoe')
    
    # Summary
    doc.add_heading('Professional Summary', level=1)
    doc.add_paragraph('Motivated Software Engineer with 2+ years of experience in full-stack web development. Passionate about building scalable applications and solving complex problems.')
    
    # Skills
    doc.add_heading('Technical Skills', level=1)
    doc.add_paragraph('Programming Languages: Python, JavaScript, SQL, HTML, CSS')
    doc.add_paragraph('Frameworks & Tools: Flask, React, Node.js, Git, Docker, SQLite')
    
    # Experience
    doc.add_heading('Work Experience', level=1)
    doc.add_heading('Junior Software Developer - Tech Solutions Inc.', level=2)
    doc.add_paragraph('Jan 2022 - Present')
    doc.add_paragraph('- Developed scalable backend REST APIs using Python and Flask, improving response times by 20%.')
    doc.add_paragraph('- Implemented user authentication using bcrypt and Flask sessions.')
    doc.add_paragraph('- Collaborated with the front-end team to integrate APIs with React components.')
    
    # Education
    doc.add_heading('Education', level=1)
    doc.add_heading('Bachelor of Science in Computer Science', level=2)
    doc.add_paragraph('University of Technology, Graduated May 2021')
    
    # Projects
    doc.add_heading('Personal Projects', level=1)
    doc.add_heading('AI Resume Analyzer', level=2)
    doc.add_paragraph('Built a full-stack platform using Python, Flask, HTML, and CSS that analyzes user resumes against job descriptions. Integrated Chart.js for visualization.')
    
    doc.save('sample_resume.docx')
    print("Created 'sample_resume.docx'")

if __name__ == '__main__':
    create_sample_resume()
