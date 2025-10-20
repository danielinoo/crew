import os
import requests
from pathlib import Path

BASE_PATH = "http://localhost/static"
STORAGE_PATH = Path("./storage")

def store_image(table: str, record_id: str, img_url: str) -> str:
    """
    Scarica un'immagine da URL e la salva nello storage locale.
    Restituisce il percorso locale relativo da salvare nel DB.
    """
    folder_path = STORAGE_PATH / table / record_id
    folder_path.mkdir(parents=True, exist_ok=True)

    # Nome file derivato dall'URL
    file_name = os.path.basename(img_url.split("?")[0])
    if not file_name.lower().endswith((".jpg", ".jpeg", ".png")):
        file_name += ".jpg"

    file_path = folder_path / file_name

    # Scarica immagine
    response = requests.get(img_url, timeout=10)
    response.raise_for_status()
    with open(file_path, "wb") as f:
        f.write(response.content)

   
    relative_path = f"{BASE_PATH}/{table}/{record_id}/{file_name}"
    return relative_path
