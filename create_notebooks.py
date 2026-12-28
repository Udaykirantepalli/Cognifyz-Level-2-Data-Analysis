"""Generate the four instructional notebooks from shared analysis modules."""
from pathlib import Path
import nbformat as nb

ROOT = Path(__file__).resolve().parent
TASKS = [
    ('Task_1_Restaurant_Ratings', 'Restaurant ratings', 'ratings_analysis',
     'Compare rating intervals and examine customer voting activity. Zero ratings are treated as unrated.'),
    ('Task_2_Cuisine_Combinations', 'Cuisine combinations', 'cuisine_analysis',
     'Compare complete cuisine combinations. The ranking requires at least five rated observations.'),
    ('Task_3_Geographic_Analysis', 'Geographic analysis', 'geographic_analysis',
     'Map valid coordinates and identify dense groups using a 1 km DBSCAN radius.'),
    ('Task_4_Restaurant_Chains', 'Restaurant chains', 'restaurant_chains',
     'Compare repeated names across distinct locations. These are potential chains requiring verification.'),
]
for filename, title, module, explanation in TASKS:
    book = nb.v4.new_notebook()
    book.cells = [
        nb.v4.new_markdown_cell(f'# {title}\n\n{explanation}'),
        nb.v4.new_markdown_cell('## Load and inspect the dataset\nRun from the project root or notebooks directory. Supply dataset/restaurant_data.csv first.'),
        nb.v4.new_code_cell("from pathlib import Path\nimport sys\nroot = Path.cwd()\nif root.name == 'notebooks':\n    root = root.parent\nsys.path.insert(0, str(root))\nfrom src.data_cleaning import load_data\ndf, audit = load_data(root / 'dataset' / 'restaurant_data.csv')\nprint(audit)\ndisplay(df.head())"),
        nb.v4.new_markdown_cell('## Run the analysis\nCharts are written to the project visualization directory. The returned tables contain the calculated results.'),
        nb.v4.new_code_cell(f"from src import {module}\ncharts = root / 'visualizations'\ncharts.mkdir(exist_ok=True)\ntables = {module}.analyze(df, charts)\nfor name, table in tables.items():\n    print(name)\n    display(table.head(10))"),
        nb.v4.new_markdown_cell('## Review the findings\nUse the displayed sample counts when interpreting averages. Review the generated charts and the final report after running main.py. Results depend on the supplied dataset.'),
    ]
    book.metadata.kernelspec = {'display_name': 'Python 3', 'language': 'python', 'name': 'python3'}
    destination = ROOT / 'notebooks'
    destination.mkdir(exist_ok=True)
    nb.write(book, destination / f'{filename}.ipynb')
