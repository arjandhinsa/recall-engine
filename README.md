
# CSCK541_GroupB - University Record Management System

## What is this project?

This repository contains the database component of a Python-based **University Record Management System**, developed using SQLAlchemy and SQLite. The system models academic, research, and administrative relationships within a university setting. It is designed to integrate seamlessly with a future GUI or command-line interface.

## Key Features

- ✅ Fully normalized database schema using SQLAlchemy ORM
- ✅ 13 core entities with relational integrity
- ✅ Enum and CheckConstraint validation
- ✅ Support for many-to-many associations (e.g., students to courses, lecturers to research projects)
- ✅ Backref/back_populates for intuitive entity relationships
- ✅ Ready for expansion with a frontend or REST API

## Record Formats

The system manages the following entities:

### Main Agents:
- **Student**
    - id, name, surname, dob, contact info, advisor, enrolled programme, courses, grades, organisations
- **Lecturer**
    - id, name, surname, department, academic qualifications, courses, advisees, research, publications
- **Non-Academic Staff**
    - id, name, surname, job title, contract, department

### Abstract/Relational Entities:
- **Course**
- **Department**
- **Programme**
- **Research Project**
- **Committee**
- **Organisation**
- **Grades**
- **Disciplinary Records**
- **Publications**
- **Contract**

## Data Storage

Data is persisted using SQLite (`university.db`). The schema is automatically generated via SQLAlchemy's `Base.metadata.create_all()`.

## Repository Structure

```
CSCK541_GroupB
├── README.md                      # Project readme file with overview and instructions
├── university_schema_fixed.py     # Python file containing the full SQLAlchemy schema
├── university.db                  # SQLite database (auto-created)
```

## How do I get set up?

### 1. Clone the Repository

```bash
git clone <repository-url>
cd CSCK541_GroupB
```

### 2. Set Up the Environment

You can use Anaconda/Miniconda or virtualenv:

```bash
conda create --name university_db_env python=3.10 -y
conda activate university_db_env
```

### 3. Install Dependencies

```bash
pip install sqlalchemy
```

## Running the Schema

To initialize the database:

```bash
python university_schema_fixed.py
```

This will generate `university.db` with all tables defined in the schema.

## Known Issues

- This is the database layer only. Full CRUD operations will be implemented later.
- No frontend/GUI integration yet (planned in next development phase).
- Requires Python 3.10+ and SQLAlchemy 1.4+

## Who do I talk to?

**Developer:** [Your Name Here]  
**Email:** [Your Email Here]  
**Course:** MSc Data Science & AI — University of Liverpool
