# FindBack – Smart Lost and Found Management System

## About the Project
FindBack is a Python-based Lost and Found Management System developed as part of the Computational Thinking and Programming course. It helps users report lost and found items, search records, identify potential matches and track recovered items.

## Features
- Report lost items
- Report found items
- Search items using keywords
- Find potential matches through a rule-based scoring system
- Mark items as recovered
- View system statistics

## Matching Algorithm
FindBack uses a rule-based scoring algorithm to rank potential matches out of 100.

| Matching Criterion | Weight |
|---|---:|
| Category | 30 |
| Item Name | 25 |
| Colour | 15 |
| Location | 15 |
| Description Word Matching | 10 |
| Date Closeness | 5 |
| **Total** | **100** |

Matches below a score of 30 are excluded. Remaining matches are displayed in descending order of score.

## Python Concepts Used
- Functions
- Lists and Dictionaries
- Sets
- Loops and Conditional Statements
- CSV File Handling
- Exception Handling
- Python Libraries: csv, datetime, os

## Data Storage
The system uses CSV files for storing and retrieving lost and found item records.

## How to Run
1. Install Python.
2. Download or clone this repository.
3. Open the project folder.
4. Run the main Python file.

## Testing
- Successful matching between lost and found items
- Invalid menu inputs
- Date validation
- Blank date handling
- Exit functionality
- Statistics generation

## Future Improvements
- Graphical interface using Tkinter
- Notifications to owners
- Enhanced matching capabilities

## Developed By
Team FindBack
Medhya Yadav
Prinjal Singh
Chhavi Jain
Riya Bhalla


Computational Thinking and Programming (2026CSAE100)


![Screenshot 1](Screenshot%202026-11-30%20134817.png)

![Screenshot 2](Screenshot%202026-11-30%20135113.png)


![Screenshot 3](Screenshot%202026-11-30%20220327.png)


![Screenshot 4](Screenshot%202026-11-30%20222236.png)
