"""Execute notebooks against the supplied dataset and save their outputs."""
from pathlib import Path
import nbformat
from nbclient import NotebookClient

root = Path(__file__).resolve().parent
for path in sorted((root / 'notebooks').glob('*.ipynb')):
    book = nbformat.read(path, as_version=4)
    NotebookClient(book, timeout=180, kernel_name='python3',
                   resources={'metadata': {'path': str(root)}}).execute()
    nbformat.write(book, path)
    print(f'Executed {path.name}')
